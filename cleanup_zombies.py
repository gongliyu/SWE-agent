import os
import json
import shutil
import sys


def clean_zombies(base_dir):
    if not os.path.exists(base_dir):
        print(f"⚠️ 目录 {base_dir} 不存在，跳过清理。")
        return

    removed_count = 0

    # 获取该目录下所有的 instance 文件夹
    try:
        items = os.listdir(base_dir)
    except Exception as e:
        print(f"⚠️ 无法读取目录 {base_dir}: {e}")
        return

    instance_dirs = [os.path.join(base_dir, d) for d in items if os.path.isdir(os.path.join(base_dir, d))]

    for instance_dir in instance_dirs:
        # 寻找 .traj 文件
        traj_files = [f for f in os.listdir(instance_dir) if f.endswith(".traj")]

        is_zombie = False
        reason = ""

        if len(traj_files) == 0:
            is_zombie = True
            reason = "缺少 .traj 轨迹文件 (断网或闪退未生成)"
        else:
            # 读取第一个找到的 traj 文件
            traj_path = os.path.join(instance_dir, traj_files[0])
            try:
                with open(traj_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                    info = data.get("info", {})
                    exit_status = info.get("exit_status", "unknown")

                    if exit_status in ["exit_error", "error"]:
                        is_zombie = True
                        reason = f"模型运行报错终止 (内部状态: {exit_status})"
                    elif "exit_status" not in info:
                        is_zombie = True
                        reason = "轨迹文件异常 (缺少 exit_status 字段)"

            except json.JSONDecodeError:
                is_zombie = True
                reason = "无法解析 .traj 文件 (JSON 文件已损坏)"
            except Exception as e:
                is_zombie = True
                reason = f"读取文件时发生未知错误: {e}"

        # 毫不留情地删除整个文件夹！
        if is_zombie:
            instance_name = os.path.basename(instance_dir)
            print(f"🗑️ 发现失败实例，正在清理: {instance_name}")
            print(f"   ↳ 原因: {reason}")
            try:
                shutil.rmtree(instance_dir)
                removed_count += 1
            except Exception as e:
                print(f"   ❌ 删除失败: {e}")

    if removed_count > 0:
        print(f"✅ [{base_dir}] 清理完成！共清除了 {removed_count} 个无效实例目录。\n")
    else:
        print(f"✨ [{base_dir}] 状态良好，没有发现报错或损坏的实例目录。\n")


if __name__ == "__main__":
    target_dirs = []

    # 如果通过命令行传入了具体目录，就只清理该目录
    if len(sys.argv) > 1:
        target_dirs = [sys.argv[1]]
    else:
        # 默认遍历 trajectories 下面的所有运行批次
        traj_root = "trajectories"
        if os.path.exists(traj_root):
            for d in os.listdir(traj_root):
                full_path = os.path.join(traj_root, d)
                if os.path.isdir(full_path):
                    target_dirs.append(full_path)
        else:
            print("⚠️ 未找到 trajectories 目录，无需清理。")

    # 执行清理逻辑
    for t_dir in target_dirs:
        clean_zombies(t_dir)