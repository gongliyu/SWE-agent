import json
from pathlib import Path

# 1. 读取你刚才用 merge-preds 生成的文件（虽然叫 jsonl，但其实是 json）
input_path = Path("partial_gpt_53_preds.jsonl")
preds = json.loads(input_path.read_text())

# 2. 把它展平为 SWE-bench 需要的格式
data =[]
for key, value in preds.items():
    # 强制把字典的 key 变成 instance_id 塞进对象里
    data.append({"instance_id": key, **value})

# 3. 转成真正的 jsonl 字符串并按行拼接
jsonl_lines = [json.dumps(d) for d in data]

# 4. 保存为一个新的标准文件
output_path = Path("real_partial_gpt_53_preds.jsonl")
output_path.write_text("\n".join(jsonl_lines))

print(f"✅ 转换成功！共包含 {len(data)} 个评测结果。")
print(f"请使用 {output_path.absolute()} 去跑 SWE-bench 评测！")