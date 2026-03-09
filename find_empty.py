import json
from argparse import ArgumentParser
from pathlib import Path

parser = ArgumentParser()
parser.add_argument('pred_path', type=Path)
args = parser.parse_args()

# 1. 读取你的预测结果文件
with open(args.pred_path, "r") as f:
    preds = json.load(f)

print(f"✅ JSON 文件中实际包含的 case 数量: {len(preds)}")

# 2. 检查是否有交白卷的异常 case
anomalies =[]
for instance_id, data in preds.items():
    # 检查 model_patch 字段是否存在
    if "model_patch" not in data:
        anomalies.append((instance_id, "完全缺少 model_patch 字段"))
    # 检查 model_patch 是否为 None
    elif data["model_patch"] is None:
        anomalies.append((instance_id, "model_patch 的值为 None"))
    # 检查 model_patch 是否为空字符串
    elif data["model_patch"].strip() == "":
        anomalies.append((instance_id, "model_patch 是空字符串 (交了白卷)"))

# 3. 打印结果
if anomalies:
    print("\n🚨 破案了！以下 case 因为没有生成有效的补丁，可能被 SWE-bench 忽略了：")
    for eid, reason in anomalies:
        print(f" ❌ {eid}  👉 原因: {reason}")
else:
    print("\n🤔 奇怪，所有 92 个 case 都有非空的 model_patch。我们需要进一步排查。")