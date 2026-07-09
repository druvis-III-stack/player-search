import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

def main():
    file_path = "足球球员数据.xlsx"
    try:
        df = pd.read_excel(file_path)
    except FileNotFoundError:
        print(f"错误：未找到文件 {file_path}，请确认文件路径。")
        return
    except Exception as e:
        print(f"读取文件失败：{e}")
        return

    print(f"成功读取文件，共 {len(df)} 行，列名如下：")
    for i, col in enumerate(df.columns, 1):
        print(f"{i}. {col}")

    current_df = df.copy()
    remaining_cols = list(df.columns)

    round_num = 1
    while True:
        if not remaining_cols:
            print("\n所有可查询的信息种类已用完。")
            break

        print(f"\n===== 第 {round_num} 轮 =====")
        print("当前可查询的信息种类：")
        for idx, col in enumerate(remaining_cols, 1):
            print(f"{idx}. {col}")

        choice = input("\n请选择信息种类的编号（输入数字），或输入 '停' 结束：").strip()
        if choice.lower() == '停':
            print("结束筛选。")
            break

        if not choice.isdigit():
            print("输入无效，请输入数字或 '停'。")
            continue
        choice_idx = int(choice) - 1
        if choice_idx < 0 or choice_idx >= len(remaining_cols):
            print("编号超出范围，请重新输入。")
            continue

        selected_col = remaining_cols[choice_idx]

        value = input(f"请输入 '{selected_col}' 的筛选值：").strip()

        mask = current_df[selected_col].astype(str).str.lower() == value.lower()
        filtered_df = current_df[mask]

        if filtered_df.empty:
            print(f"没有找到 '{selected_col}' 为 '{value}' 的记录。当前仍保留上一轮结果。")
            remaining_cols.pop(choice_idx)
            round_num += 1
            continue

        current_df = filtered_df
        print(f"\n筛选后共有 {len(current_df)} 条记录（全部显示）：")
        print(current_df.to_string(index=False))

        remaining_cols.pop(choice_idx)
        round_num += 1

        if len(current_df) == 1:
            print("\n已找到唯一匹配的记录！")
            break

    print("\n最终筛选结果：")
    print(current_df.to_string(index=False))

if __name__ == "__main__":
    main()
