# -*- coding: utf-8 -*-
"""
文章词频分析系统
功能：URL 正文抓取、jieba 分词、停用词/低频词过滤、Top20 词频排行、7 种 Pyecharts 图表。
运行：python -m streamlit run app.py
"""

import html
import re
import time
from collections import Counter
from datetime import datetime

import jieba
import pandas as pd
import requests
import streamlit as st
from bs4 import BeautifulSoup
from pyecharts import options as opts
from pyecharts.charts import Bar, Funnel, Line, Pie, Radar, Scatter, WordCloud
from streamlit_echarts import st_pyecharts

st.set_page_config(
    page_title="词频分析小站",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================
# 页面样式
# =========================
st.markdown(
    """
    <style>
        #MainMenu, footer, header {visibility: hidden;}

        .stApp {
            background: #F4F7FE;
            color: #111827;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
                         "PingFang SC", "Microsoft YaHei", sans-serif;
        }

        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
            max-width: 1440px;
        }

        [data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid #E8EEF9;
        }

        [data-testid="stSidebar"] .block-container {
            padding-top: 1.6rem;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF;
            border: 1px solid #E8EEF9 !important;
            border-radius: 22px !important;
            box-shadow: 0 10px 30px rgba(37, 99, 235, 0.06);
            padding: 18px 20px !important;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 22px;
        }

        .brand-logo {
            width: 44px;
            height: 44px;
            border-radius: 15px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-size: 22px;
            font-weight: 900;
            background: linear-gradient(135deg, #2563EB, #7C3AED);
            box-shadow: 0 10px 22px rgba(37, 99, 235, .25);
        }

        .brand-title {
            font-size: 21px;
            font-weight: 900;
            color: #111827;
            line-height: 1.1;
        }

        .brand-subtitle {
            font-size: 12px;
            color: #8A94A6;
            margin-top: 3px;
        }

        .page-title {
            font-size: 30px;
            font-weight: 900;
            color: #111827;
            margin: 0;
            letter-spacing: -.5px;
        }

        .page-desc {
            color: #7B8497;
            font-size: 14px;
            margin: 7px 0 0 0;
        }

        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 9px 14px;
            border-radius: 999px;
            background: #ECFDF5;
            color: #047857;
            border: 1px solid #A7F3D0;
            font-size: 13px;
            font-weight: 700;
            white-space: nowrap;
        }

        .metric-card {
            background: #FFFFFF;
            border: 1px solid #E8EEF9;
            border-radius: 20px;
            padding: 20px;
            box-shadow: 0 10px 28px rgba(37, 99, 235, .05);
            display: flex;
            align-items: center;
            gap: 15px;
            height: 100%;
        }

        .metric-icon {
            width: 48px;
            height: 48px;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            flex-shrink: 0;
        }

        .icon-blue {background: #EAF2FF; color: #2563EB;}
        .icon-green {background: #E7F9F1; color: #10B981;}
        .icon-purple {background: #F1ECFF; color: #7C3AED;}
        .icon-orange {background: #FFF2E8; color: #F97316;}

        .metric-label {
            color: #7B8497;
            font-size: 13px;
            margin-bottom: 4px;
        }

        .metric-value {
            color: #111827;
            font-size: 26px;
            font-weight: 900;
            line-height: 1.1;
        }

        .metric-unit {
            font-size: 13px;
            color: #8A94A6;
            font-weight: 600;
            margin-left: 3px;
        }

        .panel-head {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 12px;
            margin-bottom: 16px;
        }

        .panel-title {
            display: flex;
            align-items: center;
            gap: 9px;
            font-size: 18px;
            font-weight: 900;
            color: #111827;
            margin: 0;
        }

        .panel-desc {
            color: #8A94A6;
            font-size: 12px;
            margin: 5px 0 0 28px;
        }

        .title-icon {
            width: 28px;
            height: 28px;
            border-radius: 10px;
            background: linear-gradient(135deg, #EAF2FF, #F1ECFF);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 15px;
        }

        .rank-scroll {
            max-height: 590px;
            overflow-y: auto;
            padding-right: 8px;
        }

        .rank-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 13px 24px;
        }

        @media (max-width: 1100px) {
            .rank-grid {grid-template-columns: 1fr;}
        }

        .rank-row {
            display: grid;
            grid-template-columns: 32px minmax(72px, 112px) 1fr 48px;
            align-items: center;
            gap: 10px;
        }

        .rank-badge {
            width: 27px;
            height: 27px;
            border-radius: 9px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
            font-weight: 900;
            color: #64748B;
            background: #F1F5F9;
        }

        .rank-badge.top1 {color: #fff; background: linear-gradient(135deg, #F97316, #FB923C);}
        .rank-badge.top2 {color: #fff; background: linear-gradient(135deg, #2563EB, #60A5FA);}
        .rank-badge.top3 {color: #fff; background: linear-gradient(135deg, #7C3AED, #A78BFA);}

        .rank-word {
            font-size: 14px;
            font-weight: 800;
            color: #1F2937;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .bar-track {
            height: 8px;
            border-radius: 999px;
            background: #EEF2F7;
            overflow: hidden;
        }

        .bar-fill {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #2563EB, #60A5FA);
        }

        .rank-row:nth-child(3n) .bar-fill {
            background: linear-gradient(90deg, #7C3AED, #A78BFA);
        }

        .rank-row:nth-child(3n+1) .bar-fill {
            background: linear-gradient(90deg, #F97316, #FDBA74);
        }

        .rank-count {
            text-align: right;
            font-size: 13px;
            font-weight: 900;
            color: #334155;
        }

        .welcome-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-top: 18px;
        }

        @media (max-width: 1100px) {
            .welcome-grid {grid-template-columns: repeat(2, 1fr);}
        }

        .welcome-card {
            background: #FFFFFF;
            border: 1px solid #E8EEF9;
            border-radius: 20px;
            padding: 22px;
            box-shadow: 0 10px 30px rgba(37, 99, 235, .05);
        }

        .welcome-card .num {
            width: 36px;
            height: 36px;
            border-radius: 13px;
            background: linear-gradient(135deg, #2563EB, #7C3AED);
            color: white;
            font-weight: 900;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 13px;
        }

        .welcome-card h3 {
            margin: 0 0 7px 0;
            font-size: 16px;
        }

        .welcome-card p {
            margin: 0;
            color: #7B8497;
            line-height: 1.7;
            font-size: 13px;
        }

        .tip-box {
            margin-top: 16px;
            padding: 15px 18px;
            border-radius: 16px;
            background: #EFF6FF;
            border: 1px solid #BFDBFE;
            color: #1E40AF;
            line-height: 1.8;
            font-size: 13px;
        }

        .stButton > button {
            border-radius: 13px;
            min-height: 42px;
            font-weight: 850;
            transition: all .2s ease;
        }

        .stButton > button[kind="primary"],
        .stButton > button[data-kind="primary"] {
            background: linear-gradient(135deg, #2563EB, #4F46E5) !important;
            border: none !important;
            color: #fff !important;
            box-shadow: 0 10px 22px rgba(37, 99, 235, .25);
        }

        .stButton > button:not([kind="primary"]):not([data-kind="primary"]) {
            background: #fff !important;
            border: 1px solid #D8E2F5 !important;
            color: #2563EB !important;
        }

        .stDownloadButton > button {
            border-radius: 12px;
            background: #EFF6FF !important;
            border: 1px solid #BFDBFE !important;
            color: #1D4ED8 !important;
            font-weight: 850;
        }

        .stTextInput > div > div > input,
        .stTextArea textarea {
            border-radius: 13px;
        }

        .footer {
            text-align: center;
            color: #A0A8B8;
            font-size: 12px;
            margin-top: 24px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================
# 常量配置
# =========================
STOP_WORDS = {
    "的", "了", "和", "是", "在", "我", "你", "他", "她", "它", "们",
    "这", "那", "就", "都", "也", "还", "又", "不", "有", "为", "以",
    "及", "与", "或", "而", "但", "如", "如果", "因为", "所以", "对",
    "从", "到", "上", "下", "中", "里", "个", "着", "过", "地", "得",
    "吗", "呢", "吧", "啊", "呀", "哦", "会", "能", "可以", "一个",
    "没有", "我们", "你们", "他们", "这个", "那个", "什么", "怎么",
    "这样", "这种", "这些", "那些", "进行", "通过", "需要", "使用",
    "以及", "或者", "但是", "不是", "就是", "已经", "自己", "时候",
    "https", "http", "www", "com", "cn", "html", "div", "span", "href",
    "button", "script", "style", "value", "class", "id", "title", "img",
    "text", "width", "height", "function", "return", "true", "false",
    "文字", "图片", "文章", "内容", "时间", "来源", "作者", "编辑",
}

jieba.load_userdict([
    "人工智能", "机器学习", "深度学习", "数据分析", "大数据",
    "Python", "Streamlit", "Pyecharts", "jieba", "爬虫",
])

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

CHART_TYPES = ["柱状图", "折线图", "饼图", "词云图", "散点图", "漏斗图", "雷达图"]
EXAMPLE_URL = "https://www.runoob.com/python3/python3-tutorial.html"


# =========================
# 数据处理
# =========================
def fetch_article_text(url: str) -> str:
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    if response.apparent_encoding:
        response.encoding = response.apparent_encoding

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text: str, min_len: int, use_stopwords: bool):
    words = []
    for word in jieba.lcut(text):
        word = word.strip()
        if not re.fullmatch(r"[一-龥A-Za-z]+", word):
            continue
        if len(word) < min_len:
            continue
        if use_stopwords and word.lower() in STOP_WORDS:
            continue
        words.append(word)
    return words


def count_words(words, min_frequency=1, excluded=None, top_n=20):
    excluded = set(excluded or [])
    counter = Counter(words)
    result = []
    for word, count in counter.most_common():
        if count < min_frequency or word in excluded:
            continue
        result.append((word, count))
    return result[:top_n]


def build_chart(chart_type: str, data):
    words = [x[0] for x in data]
    values = [x[1] for x in data]

    if chart_type == "柱状图":
        return (
            Bar(init_opts=opts.InitOpts(width="100%", height="430px"))
            .add_xaxis(words)
            .add_yaxis(
                "词频", values, bar_max_width=34,
                label_opts=opts.LabelOpts(position="top", font_size=9),
                itemstyle_opts=opts.ItemStyleOpts(color="#3B82F6"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Top20 词频柱状图", pos_left="center"),
                xaxis_opts=opts.AxisOpts(axislabel_opts={"rotate": 38, "fontSize": 10}),
                yaxis_opts=opts.AxisOpts(name="出现次数"),
                tooltip_opts=opts.TooltipOpts(trigger="axis"),
                toolbox_opts=opts.ToolboxOpts(),
            )
        )

    if chart_type == "折线图":
        return (
            Line(init_opts=opts.InitOpts(width="100%", height="430px"))
            .add_xaxis(words)
            .add_yaxis(
                "词频", values, is_smooth=True,
                linestyle_opts=opts.LineStyleOpts(width=3, color="#2563EB"),
                itemstyle_opts=opts.ItemStyleOpts(color="#2563EB"),
                areastyle_opts=opts.AreaStyleOpts(opacity=0.14),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="词频趋势折线图", pos_left="center"),
                xaxis_opts=opts.AxisOpts(axislabel_opts={"rotate": 38}),
                yaxis_opts=opts.AxisOpts(name="出现次数"),
                tooltip_opts=opts.TooltipOpts(trigger="axis"),
            )
        )

    if chart_type == "饼图":
        return (
            Pie(init_opts=opts.InitOpts(width="100%", height="430px"))
            .add("", data, radius=["38%", "66%"])
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Top20 词频占比", pos_left="center"),
                legend_opts=opts.LegendOpts(type_="scroll", orient="vertical", pos_right="1%"),
            )
        )

    if chart_type == "词云图":
        return (
            WordCloud(init_opts=opts.InitOpts(width="100%", height="430px"))
            .add("词频", data, word_size_range=[14, 68], shape="circle")
            .set_global_opts(title_opts=opts.TitleOpts(title="关键词词云图", pos_left="center"))
        )

    if chart_type == "散点图":
        return (
            Scatter(init_opts=opts.InitOpts(width="100%", height="430px"))
            .add_xaxis(words)
            .add_yaxis(
                "词频", values, symbol_size=13,
                itemstyle_opts=opts.ItemStyleOpts(color="#06B6D4"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="词频分布散点图", pos_left="center"),
                xaxis_opts=opts.AxisOpts(axislabel_opts={"rotate": 38}),
                yaxis_opts=opts.AxisOpts(name="出现次数"),
            )
        )

    if chart_type == "漏斗图":
        return (
            Funnel(init_opts=opts.InitOpts(width="100%", height="430px"))
            .add("词频", data, sort_="descending", label_opts=opts.LabelOpts(position="inside"))
            .set_global_opts(title_opts=opts.TitleOpts(title="词频递减漏斗图", pos_left="center"))
        )

    radar_data = data[:10]
    names = [x[0] for x in radar_data]
    vals = [x[1] for x in radar_data]
    max_v = max(vals) if vals else 1
    return (
        Radar(init_opts=opts.InitOpts(width="100%", height="430px"))
        .add_schema(schema=[opts.RadarIndicatorItem(name=n, max_=max_v) for n in names])
        .add("词频", [vals], color="#7C3AED", areastyle_opts=opts.AreaStyleOpts(opacity=.22))
        .set_global_opts(title_opts=opts.TitleOpts(title="Top10 雷达图", pos_left="center"))
    )


def metric_card(icon, color_class, label, value, unit=""):
    return f"""
    <div class="metric-card">
        <div class="metric-icon {color_class}">{icon}</div>
        <div>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}<span class="metric-unit">{unit}</span></div>
        </div>
    </div>
    """


# =========================
# 侧边栏
# =========================
with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-logo">W</div>
            <div>
                <div class="brand-title">词频分析小站</div>
                <div class="brand-subtitle">Word Frequency Studio</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### ⚙️ 分析设置")
    chart_type = st.selectbox("图表类型", CHART_TYPES, index=0)
    use_stopwords = st.checkbox("过滤停用词", value=True)
    min_len = st.slider("最小词语长度", 1, 4, 2)
    min_frequency = st.slider("最低词频", 1, 100, 1)

    excluded_words = []
    if st.session_state.get("article"):
        preview = [
            w for w, _ in Counter(
                tokenize(st.session_state["article"]["text"], min_len, use_stopwords)
            ).most_common(60)
        ]
        excluded_words = st.multiselect("排除关键词", preview, default=[])

    st.markdown("---")
    if st.button("🧹 清空当前结果", use_container_width=True):
        st.session_state.pop("article", None)
        st.rerun()

    st.caption("文本仅在当前会话中处理，不会保存原文。")


# =========================
# 数据导入区
# =========================
with st.expander("🔗 数据导入 / 输入文章链接", expanded=not st.session_state.get("article")):
    if "url_input" not in st.session_state:
        st.session_state.url_input = ""

    input_col, example_col = st.columns([5, 1.2])
    with input_col:
        url = st.text_input(
            "文章 URL",
            key="url_input",
            placeholder="请输入以 http:// 或 https:// 开头的文章地址",
            label_visibility="collapsed",
        )
    with example_col:
        example_clicked = st.button("填入示例", use_container_width=True)

    run_col, tip_col = st.columns([1.2, 4])
    with run_col:
        analyze_clicked = st.button("🚀 开始分析", type="primary", use_container_width=True)

    if example_clicked:
        st.session_state.url_input = EXAMPLE_URL
        st.rerun()

    if analyze_clicked:
        if not url.strip():
            st.warning("请先输入文章链接。")
        elif not url.startswith(("http://", "https://")):
            st.error("链接必须以 http:// 或 https:// 开头。")
        else:
            try:
                with st.spinner("正在抓取网页并进行分词统计……"):
                    start = time.time()
                    text = fetch_article_text(url.strip())
                    elapsed = time.time() - start

                if len(text) < 50:
                    st.error("正文内容过少，可能是动态页面、登录页面或网站限制访问。")
                else:
                    st.session_state["article"] = {
                        "url": url.strip(),
                        "text": text,
                        "chars": len(text),
                        "elapsed": elapsed,
                        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }
                    st.success("分析完成，结果已更新。")
                    st.rerun()
            except requests.exceptions.RequestException as error:
                st.error(f"网页请求失败：{error}")
            except Exception as error:
                st.error(f"程序运行出错：{error}")

article = st.session_state.get("article")

# =========================
# 未分析状态
# =========================
if article is None:
    st.markdown(
        """
        <div>
            <h1 class="page-title">词频统计结果</h1>
            <p class="page-desc">输入文章链接后，将自动完成正文抓取、中文分词、词频排行与可视化展示。</p>
        </div>
        <div class="welcome-grid">
            <div class="welcome-card"><div class="num">1</div><h3>正文抓取</h3><p>根据 URL 获取网页正文，自动清理脚本和样式内容。</p></div>
            <div class="welcome-card"><div class="num">2</div><h3>中文分词</h3><p>使用 jieba 分词，并过滤标点、单字和停用词。</p></div>
            <div class="welcome-card"><div class="num">3</div><h3>词频统计</h3><p>统计高频关键词，支持最低词频和排除词筛选。</p></div>
            <div class="welcome-card"><div class="num">4</div><h3>可视化展示</h3><p>提供柱状图、词云图、饼图等 7 种交互图表。</p></div>
        </div>
        <div class="tip-box">
            推荐测试链接：<a href="https://www.runoob.com/python3/python3-tutorial.html" target="_blank">
            https://www.runoob.com/python3/python3-tutorial.html</a>
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================
# 分析结果仪表盘
# =========================
else:
    words = tokenize(article["text"], min_len, use_stopwords)
    counter = Counter(words)
    top_data = count_words(words, min_frequency, excluded_words, 20)

    head_l, head_r = st.columns([3, 1])
    with head_l:
        st.markdown(
            """
            <h1 class="page-title">词频统计结果</h1>
            <p class="page-desc">基于 jieba 分词与词频统计算法，快速提炼文章核心关键词与词频分布。</p>
            """,
            unsafe_allow_html=True,
        )
    with head_r:
        st.markdown(
            f"""
            <div style="display:flex;justify-content:flex-end;padding-top:10px;">
                <span class="status-pill">✅ 分析完成 · {article["elapsed"]:.2f}s</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(metric_card("📄", "icon-blue", "正文长度", f'{article["chars"]:,}', "字"), unsafe_allow_html=True)
    with m2:
        st.markdown(metric_card("🔤", "icon-green", "有效词数", f'{len(words):,}', "个"), unsafe_allow_html=True)
    with m3:
        st.markdown(metric_card("🏷️", "icon-purple", "不同关键词", f'{len(counter):,}', "个"), unsafe_allow_html=True)
    with m4:
        st.markdown(metric_card("⏱️", "icon-orange", "分析耗时", f'{article["elapsed"]:.2f}', "秒"), unsafe_allow_html=True)

    st.markdown("")

    if not top_data:
        st.warning("当前筛选条件下没有结果，请降低最低词频、调小词语长度或取消排除词。")
    else:
        max_count = max(c for _, c in top_data)
        df = pd.DataFrame(
            [{"排名": i + 1, "关键词": w, "词频": c} for i, (w, c) in enumerate(top_data)]
        )

        rank_col, action_col = st.columns([5, 1.2])
        with rank_col:
            st.markdown(
                """
                <div class="panel-head">
                    <div>
                        <h2 class="panel-title"><span class="title-icon">🏆</span>关键词词频排行</h2>
                        <div class="panel-desc">按出现次数从高到低展示 Top20，进度条按最高词频归一化。</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with action_col:
            csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
            st.download_button("⬇️ 导出 CSV", csv_bytes, "top20_keywords.csv", "text/csv")

        rows_html = []
        for i, (word, count) in enumerate(top_data):
            badge_class = "top1" if i == 0 else "top2" if i == 1 else "top3" if i == 2 else ""
            width = count / max_count * 100
            safe_word = html.escape(word)
            rows_html.append(
                f"""
                <div class="rank-row">
                    <div class="rank-badge {badge_class}">{i + 1}</div>
                    <div class="rank-word" title="{safe_word}">{safe_word}</div>
                    <div class="bar-track"><div class="bar-fill" style="width:{width:.1f}%"></div></div>
                    <div class="rank-count">{count}</div>
                </div>
                """
            )

        st.markdown(
            f'<div class="rank-scroll"><div class="rank-grid">{"".join(rows_html)}</div></div>',
            unsafe_allow_html=True,
        )

        with st.expander("查看标准 Top20 表格"):
            st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("")

        chart_left, chart_right = st.columns([1.25, 1])

        with chart_left:
            st.markdown(
                f"""
                <div class="panel-head">
                    <h2 class="panel-title"><span class="title-icon">📈</span>{chart_type}</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st_pyecharts(build_chart(chart_type, top_data), height="430px", key=f"main_{chart_type}")

        with chart_right:
            st.markdown(
                """
                <div class="panel-head">
                    <h2 class="panel-title"><span class="title-icon">☁️</span>关键词词云</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if chart_type == "词云图":
                st_pyecharts(build_chart("柱状图", top_data), height="430px", key="side_bar")
            else:
                st_pyecharts(build_chart("词云图", top_data), height="430px", key="side_wordcloud")

        with st.expander("查看抓取原文与分析信息"):
            st.caption(f'分析时间：{article["time"]}')
            st.code(article["url"], language="text")
            st.text_area("正文内容", article["text"][:5000], height=260)

st.markdown('<div class="footer">词频分析小站 · Streamlit + jieba + Pyecharts</div>', unsafe_allow_html=True)
