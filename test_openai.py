import os
from openai import OpenAI

# 1. 配置基础信息
API_KEY = os.getenv("OPENAI_API_KEY", "在此处填入你从GenAI团队拿到的API_KEY")

# 🚨 注意：404 apikey not found 通常是因为 Key 和 环境（测试/生产）不匹配！
# 如果你的 Key 是生产环境的，请使用下面这个（去掉了 ppe.）：
BASE_URL = "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com/v1"

# 如果 GenAI 团队确认你的 Key 还是测试环境的，再换回带 ppe. 的：
# BASE_URL = "https://ppe.inference.generativeai.us-chicago-1.oci.oraclecloud.com/v1"

MODEL_NAME = "openai.gpt-5.3-codex"


def test_responses_api():
    if not API_KEY or "在此处填入" in API_KEY:
        print("❌ 错误: 请先设置 OPENAI_API_KEY 环境变量，或在代码中填入实际的 API Key。")
        return

    print("========================================")
    print(f"🔗 正在连接 Endpoint: {BASE_URL}")
    print(f"🤖 正在测试模型: {MODEL_NAME} (使用 Responses API)")
    print("========================================\n")

    # 初始化原生 OpenAI 客户端
    client = OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL,
    )

    try:
        # 使用最新的 Responses API (替代原有的 chat.completions)
        response = client.responses.create(
            model=MODEL_NAME,
            input="收到请回复。请用一句话告诉我 Responses API 连接测试成功。"
        )

        # Responses API 的返回值直接可以通过 output_text 获取纯文本
        reply = response.output_text

        print("✅ 测试成功！成功收到模型回复：")
        print("-" * 40)
        print(reply)
        print("-" * 40)

        # 如果你想看看 Responses API 完整的结构，可以把下面的注释打开：
        # print("\n[Responses API 原始数据结构]:")
        # print(response.model_dump_json(indent=2))

    except Exception as e:
        print("❌ 测试失败！")
        print(f"错误详情: {e}")


if __name__ == "__main__":
    test_responses_api()