#!/bin/bash

# ==========================================
# 1. 启动前的环境配置
# ==========================================
export OPENAI_API_KEY="dummy_key_for_proxy"
export LITELLM_DROP_PARAMS="True"
MODEL_NAME="openai/gpt-5.3-codex"
RUN_NAME="eval_gpt_53"

# ==========================================
# 2. 🛡️ 每次启动前，先清理僵尸目录！
# ==========================================
echo "正在检查是否有断网导致的残缺目录..."
python cleanup_zombies.py

# ==========================================
# 3. 开始批量跑测（自带完美的断点续传）
# ==========================================
# 加了 -r 防止反斜杠转义，更安全
while read -r instance_id; do
    # 注意这里 if 和[ 之间有空格！
    if [ -z "$instance_id" ]; then continue; fi

    echo "========================================"
    echo "🚀 正在处理: $instance_id"
    echo "========================================"

    sweagent run-batch \
        --config config/default.yaml \
        --agent.model.name "$MODEL_NAME" \
        --agent.model.api_base "http://127.0.0.1:4000/v1" \
        --agent.model.completion_kwargs '{"reasoning_effort": "medium"}' \
        --agent.model.max_input_tokens 272000 \
        --instances.type swe_bench \
        --instances.subset lite \
        --instances.split test \
        --instances.filter "$instance_id" \
        --output_dir "trajectories/$RUN_NAME"

done < mini_lite_instances.txt

echo "🎉 所有测试用例已处理完毕！"

# 自动调用官方工具合并所有预测结果
echo "📦 正在合并所有预测结果..."
sweagent merge-preds "trajectories/$RUN_NAME"