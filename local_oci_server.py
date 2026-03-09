import os
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from oci_openai import OciOpenAI, OciSessionAuth

# 清理环境变量，防止本地污染
os.environ.pop("OPENAI_BASE_URL", None)
os.environ.pop("OPENAI_API_BASE", None)

app = FastAPI()

# 初始化 Oracle OCI 客户端 (仅作鉴权)
client = OciOpenAI(
    base_url='https://ppe.inference.generativeai.us-chicago-1.oci.oraclecloud.com/v1',
    auth=OciSessionAuth(profile_name='DEFAULT'),
    compartment_id='ocid1.tenancy.oc1..aaaaaaaantce3zzeco5k4bk63mr5hnn5rxnlsstvo3snm2twdzk2lw6vcgyq',
)


@app.post("/{path:path}")
async def proxy_all(request: Request, path: str):
    body = await request.json()

    # 强制指定模型名（确保 Oracle 认识这个底层引擎）
    body["model"] = "openai.gpt-5.3-codex"

    print(f"\n========== 📥 收到 SWE-AGENT 请求 (/{path}) ==========")

    # ==========================================
    # 1. 100% 物理透传请求给 Oracle Responses API
    # ==========================================
    try:
        # 直接解包 SWE-agent 发来的原生 Responses payload (包含 input, tools 等)
        responses = client.responses.create(**body)

        # 将官方 Pydantic 模型无损序列化为字典
        response_dict = responses.model_dump()
    except Exception as e:
        print(f"❌ API 调用失败: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

    # ==========================================
    # 2. 🔍 标准 OpenAI Responses API 探针
    # ==========================================
    try:
        tool_called = False

        # 严格按照 OpenAI Responses API 规范，直接读取 'output' 数组
        outputs = response_dict.get("output", [])

        for item in outputs:
            if not isinstance(item, dict):
                continue

            item_type = item.get("type")

            # 情况 A：官方标准的 function_call 节点
            if item_type == "function_call":
                func_name = item.get("name", "未知工具")
                args = item.get("arguments", "{}")
                print(f"🎯 [Proxy 探针] 抓到了！模型成功调用了工具: 【{func_name}】")
                print(f"   ⚙️ 参数: {args}")
                tool_called = True

            # 情况 B：官方标准的 message (通常是模型在说话/总结)
            elif item_type == "message":
                content_blocks = item.get("content", [])
                for block in content_blocks:
                    if isinstance(block, dict) and block.get("type") == "output_text":
                        # 截取前 60 个字符打印，防止刷屏
                        text_snippet = block.get("text", "").replace("\n", " ")[:60]
                        print(f"📝 [Proxy 探针] 模型输出了纯文本: '{text_snippet}...'")

        # 如果遍历完都没发现 function_call，说明模型犯了“只哔哔不干活”的毛病
        if not tool_called:
            print("⚠️[Proxy 探针] 警告：模型本次未调用任何工具，可能产生幻觉或准备结束任务！")

    except Exception as e:
        # 隔离爆炸半径：探针如果发生意外，直接吞掉异常，绝对不能影响核心链路！
        print(f"🔍 [Proxy 探针] 解析日志时出现小插曲，已安全忽略: {e}")
    # ==========================================

    # 3. 100% 物理透传结果还给 SWE-agent / LiteLLM
    return JSONResponse(content=response_dict)


if __name__ == "__main__":
    print("🌟 启动 OCI 原生 Responses API 极简网关 (Port 4000)...")
    uvicorn.run(app, host="127.0.0.1", port=4000)