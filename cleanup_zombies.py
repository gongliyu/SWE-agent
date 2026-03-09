import os
import shutil
import glob
import json


def clean_zombies(base_dir="trajectories/eval_gpt_53"):
    if not os.path.exists(base_dir):
        print(f"📁 目录 {base_dir} 不存在，无需清理。")
        return

    zombie_count = 0
    # 遍历所有的测试用例输出目录
    for instance_dir in os.listdir(base_dir):
        full_path = os.path.join(base_dir, instance_dir)
        if not os.path.isdir(full_path):
            continue

        # 寻找该目录下的轨迹文件 (.traj)
        traj_files = glob.glob(os.path.join(full_path, "*.traj"))
        is_complete = False

        if traj_files:
            try:
                # SWE-agent 正常结束时，会在 traj 文件末尾写入包含 info 和 exit_status 的完整 JSON
                with open(traj_files[0], 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 只要包含这些正常或异常退出的标志，就说明 Agent 走完了正常的打分闭环
                    valid_exits = ["exit_status", "submitted", "exit_format", "exit_error", "exit_cost"]
                    if any(exit_flag in content for exit_flag in valid_exits):
                        is_complete = True
            except Exception as e:
                pass  # 如果文件损坏读不出，也视为不完整

        # 如果既没有 traj 文件，也没有正常退出的标志，这就是一个断网导致的僵尸目录！
        if not is_complete:
            print(f"🧹 发现残缺的僵尸目录 (硬崩溃导致): {instance_dir}，正在删除以备重试...")
            shutil.rmtree(full_path)
            zombie_count += 1

    print(f"✅ 僵尸清理完成！共清理了 {zombie_count} 个残缺用例，保留了正常的失败/成功用例。")


if __name__ == "__main__":
    # 你可以把所有的模型测试目录都加进来清理一下
    #clean_zombies("trajectories/eval_gpt_53")
    # clean_zombies("trajectories/eval_claude_opus_4_6")
    clean_zombies("trajectories/eval_claude_sonnet_4_6")
