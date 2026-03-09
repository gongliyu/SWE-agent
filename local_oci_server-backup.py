import time
import os
import json
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from oci_openai import OciOpenAI, OciSessionAuth

os.environ.pop("OPENAI_BASE_URL", None)
os.environ.pop("OPENAI_API_BASE", None)

app = FastAPI()

oracle_endpoint = 'https://ppe.inference.generativeai.us-chicago-1.oci.oraclecloud.com/v1'
compartment_id = 'ocid1.tenancy.oc1..aaaaaaaantce3zzeco5k4bk63mr5hnn5rxnlsstvo3snm2twdzk2lw6vcgyq'

client = OciOpenAI(
    base_url=oracle_endpoint,
    auth=OciSessionAuth(profile_name='DEFAULT'),
    compartment_id=compartment_id,
)


@app.post("/{path:path}")
async def proxy_all(request: Request, path: str):
    body = await request.json()

    oracle_model_id = "openai.gpt-5.3-codex"
    fake_model_id = body.get("model", "gpt-4o")

    print(f"\n========== 📥 收到 SWE-AGENT 请求 ==========")

    # 🌟 终极清洗：保持消息数组格式，但干掉 Oracle 绝对不认识的字段！
    input_data = []
    raw_messages = body.get("messages", body.get("input", []))

    for msg in raw_messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")

        # 1. 降维 content 列表为纯字符串
        if isinstance(content, list):
            text_parts = []
            for block in content:
                if isinstance(block, dict) and "text" in block:
                    text_parts.append(block["text"])
            content = "".join(text_parts)
        elif content is None:
            content = ""

        # 2. 核心清洗：Oracle 刚刚报错它不认识 tool_calls！我们把它安全地转移到 content 里。
        if "tool_calls" in msg and msg["tool_calls"]:
            tc_info = json.dumps(msg["tool_calls"], ensure_ascii=False)
            content += f"\n[Action History: {tc_info}]"

        # 3. 核心清洗：Oracle 极大概率不认识 role="tool"（工具返回结果）。我们将其伪装成 user 角色
        if role == "tool":
            role = "user"
            tool_name = msg.get("name", "unknown_tool")
            content = f"[Tool Observation from {tool_name}]:\n{content}"

        # 🎯 只把最干净的、Oracle 绝对不会报错的字段放进数组
        clean_msg = {
            "role": role,
            "content": content
        }
        input_data.append(clean_msg)

    kwargs = {
        "model": oracle_model_id,
        "input": input_data
    }

    # 适配最外层生成新动作的 Tools 格式
    if "tools" in body and body["tools"]:
        translated_tools = []
        for t in body["tools"]:
            if "function" in t:
                translated_tools.append({
                    "type": t.get("type", "function"),
                    "name": t["function"].get("name"),
                    "description": t["function"].get("description", ""),
                    "parameters": t["function"].get("parameters", {})
                })
            else:
                translated_tools.append(t)
        kwargs["tools"] = translated_tools

    print(f"🚀 转发给 Oracle (包含 {len(input_data)} 条绝对干净的历史数组)")

    try:
        responses = client.responses.create(**kwargs)
        output_text = getattr(responses, "output_text", "")
    except Exception as e:
        print(f"❌ API 调用失败: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

    # 从 Oracle 提取工具调用，包装回 Chat API 给 SWE-agent
    formatted_tool_calls = []
    output_list = getattr(responses, "output", [])
    if not isinstance(output_list, list):
        output_list = [output_list]

    for item in output_list:
        item_dict = {}
        if hasattr(item, "model_dump"):
            item_dict = item.model_dump()
        elif hasattr(item, "dict"):
            item_dict = item.dict()
        elif hasattr(item, "__dict__"):
            item_dict = item.__dict__
        elif isinstance(item, dict):
            item_dict = item

        tool_data = None
        if "action" in item_dict and hasattr(item_dict["action"], "__dict__"):
            action_dict = item_dict["action"].__dict__
            if "name" in action_dict: tool_data = action_dict
        elif "name" in item_dict and ("arguments" in item_dict or "parameters" in item_dict):
            tool_data = item_dict
        elif "function_call" in item_dict:
            tool_data = item_dict["function_call"] if isinstance(item_dict["function_call"], dict) else getattr(
                item_dict["function_call"], "__dict__", {})
        elif "tool_call" in item_dict:
            tool_data = item_dict["tool_call"] if isinstance(item_dict["tool_call"], dict) else getattr(
                item_dict["tool_call"], "__dict__", {})

        if tool_data and "name" in tool_data:
            args = tool_data.get("arguments") or tool_data.get("parameters") or "{}"
            if isinstance(args, dict):
                args = json.dumps(args)

            formatted_tool_calls.append({
                "id": f"call_{int(time.time())}",
                "type": "function",
                "function": {
                    "name": tool_data.get("name"),
                    "arguments": args
                }
            })

    message_obj = {"role": "assistant"}
    if formatted_tool_calls:
        print(f"🛠️ 成功提取到大模型原生的 Tool 调用: {formatted_tool_calls[0]['function']['name']}")
        message_obj["tool_calls"] = formatted_tool_calls
        message_obj["content"] = output_text if output_text else None
    else:
        print(f"⚠️ 未找到工具调用，返回纯文本")
        print("\n======= 🐛 侦探模式：Oracle 原始返回数据 =======")
        print(f"1. 纯文本内容 (output_text): {repr(output_text)}")
        print(f"2. 结构化内容 (output_list): {output_list}")
        print("==================================================\n")
        message_obj["content"] = output_text

    mock_response = {
        "id": f"chatcmpl-oci-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": fake_model_id,
        "choices": [{
            "index": 0,
            "message": message_obj,
            "finish_reason": "tool_calls" if formatted_tool_calls else "stop"
        }],
        "usage": {
            "prompt_tokens": len(str(input_data)) // 4,
            "completion_tokens": max(len(output_text) // 4, 1),
            "total_tokens": (len(str(input_data)) + len(output_text)) // 4
        }
    }
    return JSONResponse(content=mock_response)


if __name__ == "__main__":
    print("🌟 启动 OCI 绝对防弹网关 (Port 4000)...")
    uvicorn.run(app, host="127.0.0.1", port=4000)