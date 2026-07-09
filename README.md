# 足球球员搜索（Web）

基于 Excel 球员数据的多轮筛选工具。可用命令行（`main.py`）或网页（`app.py`）。

## 本地运行网页

```bash
cd "d:\player search"
python -m pip install -r requirements.txt
streamlit run app.py
```

浏览器打开提示的地址（一般是 http://localhost:8501 ）。

## 使用说明

1. 左侧「快捷筛选」可下拉选择 **联赛**、**大致位置（前中后场）**、**洲际**，点「应用快捷筛选」
2. 也可在「多轮筛选」里任选字段继续缩小范围（精确匹配，不区分大小写）
3. 已用字段会从列表中移除；点击「重置」回到全部数据

## 公网部署（免费）

Streamlit Community Cloud **只支持 GitHub**（不支持 Gitee），公开应用免费。

1. 注册/登录 [GitHub](https://github.com)，新建一个空仓库
2. 把本项目推送到该仓库（需包含 `app.py`、`requirements.txt`、`足球球员数据.xlsx`）
3. 打开 [https://share.streamlit.io](https://share.streamlit.io)，用 GitHub 登录
4. 选择仓库，主文件填 `app.py`，点击 Deploy
5. 获得类似 `https://你的应用名.streamlit.app` 的链接，发给他人即可使用

费用：Community Cloud 公开应用免费；你的数据量很小，免费资源足够。

## 命令行版本

```bash
python main.py
```

按提示输入编号与筛选值，输入 `停` 结束。
