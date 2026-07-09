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


def apply_filter(selected_col: str, value: str) -> None:
    current_df = st.session_state.current_df
    remaining_cols = st.session_state.remaining_cols

    mask = current_df[selected_col].astype(str).str.lower() == value.lower()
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
        return

    st.session_state.current_df = filtered_df
    st.session_state.history.append(
        {"字段": selected_col, "值": value, "结果": f"{len(filtered_df)} 条"}
    )

    if len(filtered_df) == 1:
        st.session_state.message = "已找到唯一匹配的记录！"
    else:
        st.session_state.message = f"筛选后共有 {len(filtered_df)} 条记录。"


def main() -> None:
    st.set_page_config(page_title="足球球员搜索", page_icon="⚽", layout="wide")
    st.title("足球球员搜索")
    st.caption("多轮选择字段并输入条件，逐步缩小球员范围。")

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
            value = st.text_input(f"输入「{selected_col}」的筛选值", "")
            can_filter = True

        col_a, col_b = st.columns(2)
        with col_a:
            do_filter = st.button("筛选", type="primary", disabled=not can_filter)
        with col_b:
            do_reset = st.button("重置")

        if do_reset:
            reset_state(df)
            st.rerun()

        if do_filter and selected_col is not None:
            if not value.strip():
                st.warning("请输入筛选值。")
            else:
                apply_filter(selected_col, value.strip())
                st.rerun()

        if st.session_state.history:
            st.subheader("筛选历史")
            for i, item in enumerate(st.session_state.history, 1):
                st.write(f"{i}. {item['字段']} = {item['值']} → {item['结果']}")

    if st.session_state.message:
        if "唯一" in st.session_state.message:
            st.success(st.session_state.message)
        elif "没有找到" in st.session_state.message:
            st.warning(st.session_state.message)
        else:
            st.info(st.session_state.message)

    st.subheader(f"当前结果（{len(st.session_state.current_df)} 条）")
    st.dataframe(st.session_state.current_df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
