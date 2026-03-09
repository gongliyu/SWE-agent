#!/bin/bash
# 赋予执行权限：chmod +x run_batch_claude.sh

# ==========================================
# 1. 核心配置区
# ==========================================
#export ANTHROPIC_API_KEY="sk-ant-xxxxxxxxxxxx"
export LITELLM_DROP_PARAMS="True"

# 检查是否传入了模型名称参数 ($1 代表第一个参数)
if [ -z "$1" ]; then
    echo "❌ 错误: 请提供模型名称作为参数！"
    echo "💡 用法: ./run_batch_claude.sh <model-name>"
    echo "📝 示例: ./run_batch_claude.sh claude-sonnet-4-6"
    echo "📝 示例: ./run_batch_claude.sh claude-opus-4-6"
    exit 1
fi

# 切换你想测试的模型 (取消注释你要跑的那一个)
MODEL_NAME="$1"
# MODEL_NAME="claude-opus-4-6"

# ==========================================
# 2. 🌟 动态匹配：根据模型设置 max_input_tokens
# ==========================================
if [[ "$MODEL_NAME" == *"opus"* ]]; then
    # 如果名字里包含 opus，设置为 Opus 的上限（比如 200k）
    MAX_TOKENS=1000000
elif [[ "$MODEL_NAME" == *"sonnet"* ]]; then
    # 如果名字里包含 sonnet，设置为 Sonnet 的上限
    MAX_TOKENS=1000000
else
    # 兜底默认值
    MAX_TOKENS=128000
fi

# 自动生成输出目录
RUN_NAME="eval_${MODEL_NAME//-/_}"
OUTPUT_DIR="trajectories/${RUN_NAME}"

echo "======================================================"
echo "🌟 准备进行大规模基准测试"
echo "🤖 当前评测模型: $MODEL_NAME"
echo "📏 最大输入 Tokens: $MAX_TOKENS"
echo "📂 结果输出目录: $OUTPUT_DIR"
echo "======================================================"

# ==========================================
# 3. 🛡️ 自动清理僵尸目录
# ==========================================
echo "🧹 正在检查并清理因为意外中断导致的残缺轨迹..."
python -c "
import sys
import os
try:
    from cleanup_zombies import clean_zombies
    clean_zombies(sys.argv[1])
except ImportError:
    print('未找到 cleanup_zombies.py，跳过清理。')
" "$OUTPUT_DIR"

# ==========================================
# 4. 🚀 核心跑批循环
# ==========================================
while read -r instance_id; do
    if [ -z "$instance_id" ]; then continue; fi

    echo "----------------------------------------"
    echo "🚀 [$MODEL_NAME] 正在处理: $instance_id"
    echo "----------------------------------------"

    # 💡 核心修改：将动态变量 $MAX_TOKENS 传入命令
    sweagent run-batch \
        --config config/default.yaml \
        --agent.model.name "$MODEL_NAME" \
        --agent.model.max_input_tokens "$MAX_TOKENS" \
        --agent.model.completion_kwargs '{"thinking": {"type": "adaptive"}}' \
        --agent.model.top_p null \
        --agent.model.temperature 1.0 \
        --instances.type swe_bench \
        --instances.subset lite \
        --instances.split test \
        --instances.filter "$instance_id" \
        --output_dir "$OUTPUT_DIR"

done < mini_lite_instances.txt

sweagent merge-preds "trajectories/$RUN_NAME"