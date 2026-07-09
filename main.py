import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

DATA_COLUMNS = [
    "姓名",
    "位置",
    "前中后场",
    "类型",
    "号码",
    "俱乐部",
    "联赛",
    "国籍",
    "大洲",
    "身高",
    "惯用脚",
]


def load_data(file_path: str) -> pd.DataFrame:
    df = pd.read_excel(file_path)
    df.columns = [str(c).strip() for c in df.columns]
    if "球员" in df.columns and "姓名" not in df.columns:
        df = df.rename(columns={"球员": "姓名"})
    if "背号" in df.columns and "号码" not in df.columns:
        df = df.rename(columns={"背号": "号码"})
    keep = [c for c in DATA_COLUMNS if c in df.columns]
    if not keep:
        raise ValueError(f"数据表缺少有效列，当前列名：{list(df.columns)}")
    return df[keep].copy()


def main():
    file_path = "足球球员数据.xlsx"
    try:
        df = load_data(file_path)
    except FileNotFoundError:
        print(f"错误：未找到文件 {file_path}，请确认文件路径。")
        return
    except Exception as e:
        print(f"读取文件失败：{e}")
        return

    print(f"成功读取文件，共 {len(df)} 行，列名如下：")
    for i, col in enumerate(df.columns, 1):
        print(f"{i}. {col}")

    # 提示联赛 / 大致位置 / 洲际可选值
    hint_cols = [("联赛", "联赛"), ("前中后场", "大致位置"), ("大洲", "洲际")]
    print("\n快捷参考（可在多轮筛选中选择对应编号）：")
    for col, label in hint_cols:
        if col in df.columns:
            opts = sorted(df[col].dropna().astype(str).str.strip().unique().tolist())
            print(f"  {label}（{col}）：{', '.join(opts)}")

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

        if selected_col in {"联赛", "前中后场", "大洲", "类型", "惯用脚", "位置"}:
            opts = sorted(
                current_df[selected_col].dropna().astype(str).str.strip().unique().tolist()
            )
            print(f"可选「{selected_col}」：{', '.join(opts)}")

        value = input(f"请输入 '{selected_col}' 的筛选值：").strip()

        mask = (
            current_df[selected_col].astype(str).str.strip().str.lower() == value.lower()
        )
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
