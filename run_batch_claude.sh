#!/bin/bash
# 赋予执行权限：chmod +x run_batch_claude.sh

# ==========================================
# 1. 核心配置区
# ==========================================
source keys.cfg

export LITELLM_DROP_PARAMS="True"

if [ -z "$1" ]; then
    echo "❌ 错误: 请提供模型名称作为参数！"
    echo "💡 用法: ./run_batch_claude.sh claude-sonnet-4-6"
    exit 1
fi

MODEL_NAME="$1"

# ==========================================
# 2. 🌟 动态匹配：设置 Tokens 与专属 API 参数
# ==========================================
if [[ "$MODEL_NAME" == *"sonnet"* ]]; then
    MAX_INPUT_TOKENS=1000000
    MAX_OUTPUT_TOKENS=128000  # 🚀 为 Sonnet 开启 128k 超大输出
    # Sonnet 专属：注入 beta header 解锁 128k 限制
    COMPLETION_KWARGS="{\"thinking\": {\"type\": \"adaptive\"}, \"max_tokens\": $MAX_OUTPUT_TOKENS, \"extra_headers\": {\"anthropic-beta\": \"output-128k-2025-02-19\"}}"

elif [[ "$MODEL_NAME" == *"opus"* ]]; then
    MAX_INPUT_TOKENS=1000000
    MAX_OUTPUT_TOKENS=64000   # 🧠 Opus 保持 64k
    # Opus 正常调用，不需要这个 beta header
    COMPLETION_KWARGS="{\"thinking\": {\"type\": \"adaptive\"}, \"max_tokens\": $MAX_OUTPUT_TOKENS}"

else
    MAX_INPUT_TOKENS=128000
    MAX_OUTPUT_TOKENS=8192
    COMPLETION_KWARGS="{\"max_tokens\": $MAX_OUTPUT_TOKENS}"
fi

RUN_NAME="eval_${MODEL_NAME//-/_}"
OUTPUT_DIR="trajectories/${RUN_NAME}"

echo "======================================================"
echo "🌟 准备进行大规模基准测试"
echo "🤖 当前评测模型: $MODEL_NAME"
echo "📥 最大输入 Tokens: $MAX_INPUT_TOKENS"
echo "📤 最大输出 Tokens: $MAX_OUTPUT_TOKENS (包含思考过程)"
echo "📂 结果输出目录: $OUTPUT_DIR"
echo "======================================================"

# ==========================================
# 3. 🛡️ 自动清理僵尸目录
# ==========================================
echo "🧹 正在检查并清理因为意外中断导致的残缺轨迹..."
python cleanup_zombies.py "$OUTPUT_DIR"

# ==========================================
# 4. 🚀 核心跑批全量测试
# ==========================================
echo "----------------------------------------"
echo "🚀[$MODEL_NAME] 正在处理全量 SWE-bench_verified..."
echo "----------------------------------------"

sweagent run-batch \
    --config config/default.yaml \
    --agent.model.name "$MODEL_NAME" \
    --agent.model.max_input_tokens "$MAX_INPUT_TOKENS" \
    --agent.model.completion_kwargs "$COMPLETION_KWARGS" \
    --agent.model.temperature 1.0 \
    --agent.model.top_p null \
    --agent.model.per_instance_cost_limit 0.0 \
    --agent.model.per_instance_call_limit 200 \
    --num_workers 2 \
    --random_delay_multiplier 1.5 \
    --instances.type swe_bench \
    --instances.subset verified \
    --instances.split test \
    --output_dir "$OUTPUT_DIR"

echo "🎉 测试用例处理完毕！"
sweagent merge-preds "trajectories/$RUN_NAME"
