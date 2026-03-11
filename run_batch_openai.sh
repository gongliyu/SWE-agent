#!/bin/bash

# ==========================================
# 1. 启动前的环境配置
# ==========================================
# 加载刚才配置了真实秘钥的 keys.cfg (替换掉原本的 dummy key)
source keys.cfg

export LITELLM_DROP_PARAMS="True"
MODEL_NAME="openai/responses/openai.gpt-5.3-codex"
RUN_NAME="eval_gpt_53"

# ==========================================
# 2. 🛡️ 每次启动前，先清理僵尸目录
# ==========================================
echo "正在检查是否有断网导致的残缺目录..."
python cleanup_zombies.py "trajectories/$RUN_NAME"

# ==========================================
# 3. 开始批量跑测（全量 SWE-bench_verified）
# ==========================================
echo "========================================"
echo "🚀 正在全量评测: $MODEL_NAME on SWE-bench_verified"
echo "========================================"

# 直接执行一次 run-batch 即可，不再需要 while 循环和 --instances.filter
sweagent run-batch \
    --config config/default.yaml \
    --agent.model.name "$MODEL_NAME" \
    --agent.model.api_base "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com/v1" \
    --agent.model.completion_kwargs '{"reasoning_effort": "medium"}' \
    --agent.model.max_input_tokens 272000 \
    --agent.model.per_instance_cost_limit 0.0 \
    --agent.model.total_cost_limit 0.0 \
    --agent.model.per_instance_call_limit 200 \
    --num_workers 2 \
    --random_delay_multiplier 1.5 \
    --instances.type swe_bench \
    --instances.subset verified \
    --instances.split test \
    --output_dir "trajectories/$RUN_NAME"

echo "🎉 所有测试用例已处理完毕！"

# 自动调用官方工具合并所有预测结果
echo "📦 正在合并所有预测结果..."
sweagent merge-preds "trajectories/$RUN_NAME"
