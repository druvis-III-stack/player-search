from pathlib import Path

import pandas as pd
import streamlit as st

FILE_PATH = Path(__file__).resolve().parent / "足球球员数据.xlsx"

# 有效球员字段（忽略表尾备注/空列）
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

# 快捷筛选：联赛 / 大致位置 / 洲际
QUICK_FILTERS = [
    ("联赛", "联赛"),
    ("前中后场", "大致位置（前中后场）"),
    ("大洲", "洲际"),
]


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_excel(path)
    df.columns = [str(c).strip() for c in df.columns]
    # 兼容旧列名「球员」
    if "球员" in df.columns and "姓名" not in df.columns:
        df = df.rename(columns={"球员": "姓名"})
    if "背号" in df.columns and "号码" not in df.columns:
        df = df.rename(columns={"背号": "号码"})
    keep = [c for c in DATA_COLUMNS if c in df.columns]
    if not keep:
        raise ValueError(f"数据表缺少有效列，当前列名：{list(df.columns)}")
    return df[keep].copy()


def unique_options(df: pd.DataFrame, col: str) -> list[str]:
    values = (
        df[col]
        .dropna()
        .astype(str)
        .str.strip()
        .replace("", pd.NA)
        .dropna()
        .unique()
        .tolist()
    )
    return sorted(values, key=lambda x: (len(x), x))


def init_state(df: pd.DataFrame) -> None:
    if "current_df" not in st.session_state:
        st.session_state.current_df = df.copy()
    if "remaining_cols" not in st.session_state:
        st.session_state.remaining_cols = list(df.columns)
    if "history" not in st.session_state:
        st.session_state.history = []
    if "message" not in st.session_state:
        st.session_state.message = None


def reset_state(df: pd.DataFrame) -> None:
    st.session_state.current_df = df.copy()
    st.session_state.remaining_cols = list(df.columns)
    st.session_state.history = []
    st.session_state.message = None


def apply_filter(selected_col: str, value: str) -> bool:
    """应用单字段筛选。成功缩小结果返回 True，无匹配返回 False。"""
    current_df = st.session_state.current_df
    remaining_cols = st.session_state.remaining_cols

    mask = current_df[selected_col].astype(str).str.strip().str.lower() == value.lower()
    filtered_df = current_df[mask]

    if selected_col in remaining_cols:
        remaining_cols.remove(selected_col)

    if filtered_df.empty:
        st.session_state.message = (
            f"没有找到「{selected_col}」为「{value}」的记录，已保留上一轮结果。"
        )
        st.session_state.history.append(
            {"字段": selected_col, "值": value, "结果": "无匹配（保留原结果）"}
        )
        return False

    st.session_state.current_df = filtered_df
    st.session_state.history.append(
        {"字段": selected_col, "值": value, "结果": f"{len(filtered_df)} 条"}
    )

    if len(filtered_df) == 1:
        st.session_state.message = "已找到唯一匹配的记录！"
    else:
        st.session_state.message = f"筛选后共有 {len(filtered_df)} 条记录。"
    return True


def apply_quick_filters(choices: dict[str, str]) -> None:
    """依次应用联赛 / 前中后场 / 大洲快捷筛选。"""
    applied = 0
    for col, value in choices.items():
        if not value or value == "不限":
            continue
        if col not in st.session_state.remaining_cols:
            continue
        if len(st.session_state.current_df) <= 1:
            break
        ok = apply_filter(col, value)
        applied += 1
        if not ok or len(st.session_state.current_df) <= 1:
            break

    if applied == 0:
        st.session_state.message = "请至少选择一项快捷筛选条件。"


def main() -> None:
    st.set_page_config(page_title="足球球员搜索", page_icon="⚽", layout="wide")
    st.title("足球球员搜索")
    st.caption("可先用联赛 / 大致位置 / 洲际快捷筛选，再继续多轮精确筛选。")

    if not FILE_PATH.exists():
        st.error(f"未找到数据文件：{FILE_PATH.name}，请确认文件与 app.py 在同一目录。")
        return

    try:
        df = load_data(str(FILE_PATH))
    except Exception as e:
        st.error(f"读取文件失败：{e}")
        return

    init_state(df)

    with st.sidebar:
        st.header("筛选条件")
        st.write(f"数据总量：{len(df)} 人")
        st.write(f"当前匹配：{len(st.session_state.current_df)} 人")

        can_continue = (
            len(st.session_state.current_df) > 1
            and len(st.session_state.remaining_cols) > 0
        )

        st.subheader("快捷筛选")
        st.caption("联赛、大致位置、洲际可下拉选择")
        quick_choices: dict[str, str] = {}
        for col, label in QUICK_FILTERS:
            if col not in df.columns:
                continue
            if col not in st.session_state.remaining_cols:
                st.selectbox(label, ["（已使用）"], disabled=True, key=f"quick_{col}")
                continue
            options = ["不限"] + unique_options(st.session_state.current_df, col)
            quick_choices[col] = st.selectbox(
                label,
                options,
                disabled=not can_continue,
                key=f"quick_{col}",
            )

        do_quick = st.button(
            "应用快捷筛选",
            type="primary",
            disabled=not can_continue,
            use_container_width=True,
        )

        st.divider()
        st.subheader("多轮筛选")

        remaining = st.session_state.remaining_cols
        if not remaining:
            st.warning("所有可查询字段已用完。可点击下方重置重新开始。")
            selected_col = None
            value = ""
            can_filter = False
        elif len(st.session_state.current_df) == 1:
            st.success("已找到唯一结果，可继续查看或重置。")
            selected_col = None
            value = ""
            can_filter = False
        else:
            selected_col = st.selectbox("选择信息种类", remaining)
            # 对选项较少的字段用下拉，其余用手输
            if selected_col in {"联赛", "前中后场", "大洲", "类型", "惯用脚", "位置"}:
                opts = unique_options(st.session_state.current_df, selected_col)
                value = st.selectbox(f"选择「{selected_col}」", opts) if opts else ""
            else:
                value = st.text_input(f"输入「{selected_col}」的筛选值", "")
            can_filter = True

        col_a, col_b = st.columns(2)
        with col_a:
            do_filter = st.button("筛选", disabled=not can_filter, use_container_width=True)
        with col_b:
            do_reset = st.button("重置", use_container_width=True)

        if do_reset:
            reset_state(df)
            st.rerun()

        if do_quick:
            apply_quick_filters(quick_choices)
            st.rerun()

        if do_filter and selected_col is not None:
            if not str(value).strip():
                st.warning("请输入或选择筛选值。")
            else:
                apply_filter(selected_col, str(value).strip())
                st.rerun()

        if st.session_state.history:
            st.subheader("筛选历史")
            for i, item in enumerate(st.session_state.history, 1):
                st.write(f"{i}. {item['字段']} = {item['值']} → {item['结果']}")

    if st.session_state.message:
        if "唯一" in st.session_state.message:
            st.success(st.session_state.message)
        elif "没有找到" in st.session_state.message or "请至少" in st.session_state.message:
            st.warning(st.session_state.message)
        else:
            st.info(st.session_state.message)

    st.subheader(f"当前结果（{len(st.session_state.current_df)} 条）")
    st.dataframe(st.session_state.current_df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
