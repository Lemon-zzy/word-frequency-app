# -*- coding: utf-8 -*-
"""
文章词频分析系统
功能：URL 正文抓取、jieba 分词、停用词/低频词过滤、Top20 词频表、7 种 Pyecharts 图表。
运行：python -m streamlit run app.py
"""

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

# =========================
# 页面基础配置
# =========================
st.set_page_config(
    page_title="文章词频分析系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2.5rem;
        }

        .hero-card {
            background: linear-gradient(135deg, #165DFF 0%, #4080FF 55%, #6AA1FF 100%);
            padding: 30px 34px;
            border-radius: 20px;
            color: #ffffff;
            margin-bottom: 22px;
            box-shadow: 0 12px 30px rgba(22, 93, 255, 0.22);
        }

        .hero-title {
            font-size: 34px;
            font-weight: 800;
            margin: 0 0 10px 0;
            letter-spacing: 1px;
        }

        .hero-desc {
            font-size: 15px;
            opacity: 0.92;
            margin: 0;
            line-height: 1.8;
        }

        .tip-card {
            background: #F2F7FF;
            border: 1px solid #D6E4FF;
            border-radius: 14px;
            padding: 14px 18px;
            color: #1D39C4;
            font-size: 14px;
            line-height: 1.8;
            margin-top: 12px;
        }

        .result-card {
            background: #FFFFFF;
            border: 1px solid #E8ECF3;
            border-radius: 18px;
            padding: 20px 22px;
            margin-bottom: 18px;
            box-shadow: 0 6px 18px rgba(31, 45, 61, 0.06);
        }

        .section-title {
            font-size: 21px;
            font-weight: 800;
            color: #1D2129;
            margin: 0 0 14px 0;
        }

        .section-subtitle {
            color: #86909C;
            font-size: 13px;
            margin-top: -6px;
            margin-bottom: 14px;
        }

        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E8ECF3;
            border-radius: 16px;
            padding: 16px 18px;
            box-shadow: 0 6px 18px rgba(31, 45, 61, 0.05);
        }

        div[data-testid="stMetricLabel"] p {
            color: #4E5969;
            font-weight: 600;
        }

        .stButton > button {
            border-radius: 12px;
            font-weight: 700;
            transition: all 0.2s ease;
        }

        .stButton > button[kind="primary"],
        .stButton > button[data-kind="primary"] {
            background: linear-gradient(135deg, #165DFF 0%, #4080FF 100%) !important;
            border: none !important;
            color: #FFFFFF !important;
            box-shadow: 0 8px 20px rgba(22, 93, 255, 0.25);
        }

        .stButton > button[kind="primary"]:hover,
        .stButton > button[data-kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 12px 24px rgba(22, 93, 255, 0.32);
        }

        .stButton > button:not([kind="primary"]):not([data-kind="primary"]) {
            background: #FFFFFF !important;
            border: 1px solid #D6E4FF !important;
            color: #165DFF !important;
        }

        .stDownloadButton > button {
            border-radius: 12px;
            font-weight: 700;
            background: #F2F7FF !important;
            border: 1px solid #D6E4FF !important;
            color: #165DFF !important;
        }

        [data-testid="stSidebar"] {
            background: #F7F9FC;
            border-right: 1px solid #E8ECF3;
        }

        .stTextInput > div > div > input,
        .stTextArea textarea {
            border-radius: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================
# 常量与分词配置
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

jieba.load_userdict(
    [
        "人工智能", "机器学习", "深度学习", "数据分析", "大数据",
        "Python", "Streamlit", "Pyecharts", "jieba", "爬虫",
    ]
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

CHART_TYPES = [
    "柱状图",
    "折线图",
    "饼图",
    "词云图",
    "散点图",
    "漏斗图",
    "雷达图",
]

CHART_DESCRIPTIONS = {
    "柱状图": "适合对比 Top20 关键词的出现次数。",
    "折线图": "适合观察关键词词频从高到低的变化趋势。",
    "饼图": "适合展示各关键词在 Top20 中的占比关系。",
    "词云图": "词频越高的词语，在图中显示得越大。",
    "散点图": "适合观察关键词排名与词频之间的分布关系。",
    "漏斗图": "适合展示高频词向低频词逐层递减的过程。",
    "雷达图": "展示前 10 个关键词的词频差异，避免标签过多拥挤。",
}


# =========================
# 数据处理函数
# =========================
def fetch_article_text(url: str) -> str:
    """请求 URL，解析 HTML 并提取正文文本。"""
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()

    if response.apparent_encoding:
        response.encoding = response.apparent_encoding

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize_text(text: str, min_len: int, filter_stopwords: bool):
    """中文分词，并过滤标点、数字、单字符和停用词。"""
    words = []

    for word in jieba.lcut(text):
        word = word.strip()

        if not re.fullmatch(r"[一-龥A-Za-z]+", word):
            continue

        if len(word) < min_len:
            continue

        if filter_stopwords and word.lower() in STOP_WORDS:
            continue

        words.append(word)

    return words


def count_words(words, min_frequency=1, excluded_words=None, top_n=20):
    """统计词频，并按最低词频、排除词和 TopN 进行过滤。"""
    excluded_words = set(excluded_words or [])
    counter = Counter(words)

    result = []
    for word, count in counter.most_common():
        if count < min_frequency:
            continue
        if word in excluded_words:
            continue
        result.append((word, count))

    return result[:top_n]


def build_chart(chart_type: str, top_data):
    """根据选择生成 7 种 Pyecharts 图表之一。"""
    words = [item[0] for item in top_data]
    counts = [item[1] for item in top_data]

    if not top_data:
        return None

    if chart_type == "柱状图":
        return (
            Bar(init_opts=opts.InitOpts(width="100%", height="560px"))
            .add_xaxis(words)
            .add_yaxis(
                "词频",
                counts,
                bar_max_width=42,
                label_opts=opts.LabelOpts(position="top", font_size=10),
                itemstyle_opts=opts.ItemStyleOpts(color="#165DFF"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="Top20 关键词词频柱状图",
                    pos_left="center",
                    title_textstyle_opts=opts.TextStyleOpts(font_size=18),
                ),
                xaxis_opts=opts.AxisOpts(
                    name="关键词",
                    axislabel_opts=opts.LabelOpts(rotate=40, font_size=11),
                ),
                yaxis_opts=opts.AxisOpts(name="出现次数"),
                tooltip_opts=opts.TooltipOpts(trigger="axis"),
                toolbox_opts=opts.ToolboxOpts(is_show=True),
                datazoom_opts=[opts.DataZoomOpts(type_="inside")],
            )
        )

    if chart_type == "折线图":
        return (
            Line(init_opts=opts.InitOpts(width="100%", height="560px"))
            .add_xaxis(words)
            .add_yaxis(
                "词频",
                counts,
                is_smooth=True,
                symbol="circle",
                symbol_size=8,
                linestyle_opts=opts.LineStyleOpts(width=3, color="#165DFF"),
                itemstyle_opts=opts.ItemStyleOpts(color="#165DFF"),
                label_opts=opts.LabelOpts(is_show=False),
                areastyle_opts=opts.AreaStyleOpts(opacity=0.12),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="Top20 关键词词频折线图",
                    pos_left="center",
                ),
                xaxis_opts=opts.AxisOpts(axislabel_opts={"rotate": 40}),
                yaxis_opts=opts.AxisOpts(name="出现次数"),
                tooltip_opts=opts.TooltipOpts(trigger="axis"),
                toolbox_opts=opts.ToolboxOpts(is_show=True),
            )
        )

    if chart_type == "饼图":
        return (
            Pie(init_opts=opts.InitOpts(width="100%", height="620px"))
            .add(
                "词频",
                top_data,
                radius=["38%", "68%"],
                center=["50%", "52%"],
                label_opts=opts.LabelOpts(formatter="{b}: {c} ({d}%)"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="Top20 关键词占比图",
                    pos_left="center",
                ),
                legend_opts=opts.LegendOpts(
                    type_="scroll",
                    orient="vertical",
                    pos_right="2%",
                    pos_top="15%",
                ),
                tooltip_opts=opts.TooltipOpts(
                    trigger="item",
                    formatter="{b}<br/>词频：{c}<br/>占比：{d}%",
                ),
            )
        )

    if chart_type == "词云图":
        return (
            WordCloud(init_opts=opts.InitOpts(width="100%", height="620px"))
            .add(
                series_name="词频",
                data_pair=top_data,
                word_size_range=[16, 72],
                shape="circle",
                textstyle_opts=opts.TextStyleOpts(font_family="Microsoft YaHei"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="Top20 关键词词云图",
                    pos_left="center",
                ),
                tooltip_opts=opts.TooltipOpts(is_show=True),
            )
        )

    if chart_type == "散点图":
        return (
            Scatter(init_opts=opts.InitOpts(width="100%", height="560px"))
            .add_xaxis(words)
            .add_yaxis(
                "词频",
                counts,
                symbol_size=14,
                itemstyle_opts=opts.ItemStyleOpts(color="#0FC6C2"),
                label_opts=opts.LabelOpts(position="top", formatter="{c}"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="Top20 关键词散点图",
                    pos_left="center",
                ),
                xaxis_opts=opts.AxisOpts(axislabel_opts={"rotate": 40}),
                yaxis_opts=opts.AxisOpts(name="出现次数"),
                tooltip_opts=opts.TooltipOpts(
                    trigger="item",
                    formatter="关键词：{b}<br/>词频：{c}",
                ),
                toolbox_opts=opts.ToolboxOpts(is_show=True),
            )
        )

    if chart_type == "漏斗图":
        return (
            Funnel(init_opts=opts.InitOpts(width="100%", height="620px"))
            .add(
                "词频",
                top_data,
                sort_="descending",
                gap=3,
                label_opts=opts.LabelOpts(position="inside", formatter="{b}: {c}"),
                itemstyle_opts=opts.ItemStyleOpts(border_color="#fff", border_width=1),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="Top20 关键词漏斗图",
                    pos_left="center",
                ),
                tooltip_opts=opts.TooltipOpts(trigger="item"),
            )
        )

    if chart_type == "雷达图":
        radar_data = top_data[:10]
        radar_words = [word for word, _ in radar_data]
        radar_counts = [count for _, count in radar_data]
        max_count = max(radar_counts) if radar_counts else 1

        schema = [
            opts.RadarIndicatorItem(name=word, max_=max_count)
            for word in radar_words
        ]

        return (
            Radar(init_opts=opts.InitOpts(width="100%", height="620px"))
            .add_schema(
                schema=schema,
                shape="polygon",
                splitarea_opt=opts.SplitAreaOpts(
                    is_show=True,
                    areastyle_opts=opts.AreaStyleOpts(opacity=0.08),
                ),
                axisname_opt=opts.TextStyleOpts(font_size=12, color="#1D2129"),
            )
            .add(
                "词频",
                [radar_counts],
                color="#165DFF",
                areastyle_opts=opts.AreaStyleOpts(opacity=0.22),
                linestyle_opts=opts.LineStyleOpts(width=2),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="Top10 关键词雷达图",
                    pos_left="center",
                ),
                legend_opts=opts.LegendOpts(pos_bottom="2%"),
            )
        )

    return None


# =========================
# 会话状态
# =========================
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# =========================
# 侧边栏
# =========================
with st.sidebar:
    st.markdown("## ⚙️ 分析设置")

    chart_type = st.selectbox(
        "图表类型",
        CHART_TYPES,
        index=0,
        help="选择需要展示的可视化图表，共 7 种。",
    )

    st.markdown("---")

    filter_stopwords = st.checkbox(
        "过滤停用词",
        value=True,
        help="过滤“的、了、是、在”等对主题表达帮助较小的常见词。",
    )

    min_word_len = st.slider(
        "最小词语长度",
        min_value=1,
        max_value=4,
        value=2,
        help="例如设置为 2，会过滤单字词。",
    )

    min_frequency = st.slider(
        "最低词频",
        min_value=1,
        max_value=20,
        value=1,
        help="只保留出现次数不少于该值的词语，用于过滤低频词。",
    )

    excluded_words = []
    if st.session_state.analysis_result:
        preview_words = [
            word
            for word, _ in Counter(
                tokenize_text(
                    st.session_state.analysis_result["text"],
                    min_len=min_word_len,
                    filter_stopwords=filter_stopwords,
                )
            ).most_common(20)
        ]
        excluded_words = st.multiselect(
            "排除指定关键词",
            options=preview_words,
            default=[],
            help="选择后，这些词不会出现在词频表和图表中。",
        )

    st.markdown("---")
    st.caption("数据仅在当前会话中处理，不会保存文章原文。")


# =========================
# 页面主体
# =========================
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">📊 文章词频分析系统</div>
        <p class="hero-desc">
            输入文章链接，自动完成网页正文抓取、中文分词、停用词过滤、词频统计与交互式可视化。
            支持柱状图、折线图、饼图、词云图、散点图、漏斗图和雷达图。
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

url = st.text_input(
    "文章链接",
    placeholder="请输入以 http:// 或 https:// 开头的文章地址",
    label_visibility="visible",
)

col_analyze, col_clear = st.columns([1, 1], gap="small")

with col_analyze:
    analyze_clicked = st.button("🚀 开始分析", type="primary", use_container_width=True)

with col_clear:
    clear_clicked = st.button("🧹 清空结果", use_container_width=True)

if clear_clicked:
    st.session_state.analysis_result = None
    st.rerun()

if analyze_clicked:
    if not url.strip():
        st.warning("请先输入文章链接。")
    elif not url.startswith(("http://", "https://")):
        st.error("链接格式不正确，请输入以 http:// 或 https:// 开头的完整网址。")
    else:
        try:
            with st.spinner("正在抓取网页并分析内容，请稍候……"):
                start_time = time.time()
                article_text = fetch_article_text(url.strip())
                elapsed = time.time() - start_time

            if len(article_text) < 50:
                st.error("抓取到的正文内容过少，可能是动态页面、登录页面或网站限制访问。")
            else:
                st.session_state.analysis_result = {
                    "url": url.strip(),
                    "text": article_text,
                    "char_count": len(article_text),
                    "elapsed": elapsed,
                    "analyzed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
                st.success("分析完成！下方已生成词频统计和可视化图表。")
                st.rerun()

        except requests.exceptions.MissingSchema:
            st.error("链接缺少协议头，请确认网址以 http:// 或 https:// 开头。")
        except requests.exceptions.RequestException as error:
            st.error(f"网页请求失败：{error}")
        except Exception as error:
            st.error(f"程序运行出错：{error}")

result = st.session_state.analysis_result

if result is None:
    st.markdown(
        """
        <div class="tip-card">
            <b>使用提示</b><br/>
            1. 推荐测试静态文章页，例如：
            <code>https://www.runoob.com/python3/python3-tutorial.html</code><br/>
            2. 部分需要登录、动态加载或开启反爬保护的网站可能无法直接抓取。<br/>
            3. 在左侧可以切换图表类型、调整词语长度、最低词频并排除指定关键词。
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    words = tokenize_text(
        result["text"],
        min_len=min_word_len,
        filter_stopwords=filter_stopwords,
    )

    top_data = count_words(
        words,
        min_frequency=min_frequency,
        excluded_words=excluded_words,
        top_n=20,
    )

    st.markdown(
        f"""
        <div class="result-card">
            <div class="section-title">📌 分析概览</div>
            <div class="section-subtitle">分析时间：{result["analyzed_at"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    metric_col1.metric("正文字符数", result["char_count"])
    metric_col2.metric("有效词语数", len(words))
    metric_col3.metric("展示关键词数", len(top_data))
    metric_col4.metric("抓取耗时", f'{result["elapsed"]:.2f} 秒')

    st.markdown("")

    with st.expander("📄 查看抓取到的正文内容（前 5000 字）"):
        st.write(result["text"][:5000])

    st.markdown("")

    if not top_data:
        st.warning("当前筛选条件下没有可展示的词语，请降低最低词频、调小词语长度或取消排除词。")
    else:
        table_data = pd.DataFrame(
            [
                {"排名": index + 1, "关键词": word, "词频": count}
                for index, (word, count) in enumerate(top_data)
            ]
        )

        table_col, download_col = st.columns([4, 1])

        with table_col:
            st.markdown(
                """
                <div class="result-card">
                    <div class="section-title">🏆 词频排名 Top20</div>
                    <div class="section-subtitle">表格会随左侧筛选条件实时更新。</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.dataframe(
                table_data,
                use_container_width=True,
                hide_index=True,
                height=430,
            )

        with download_col:
            st.markdown("<div style='height: 42px;'></div>", unsafe_allow_html=True)
            csv_data = table_data.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="⬇️ 下载 CSV",
                data=csv_data,
                file_name="top20_keywords.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.markdown("")

        st.markdown(
            f"""
            <div class="result-card">
                <div class="section-title">📈 可视化结果：{chart_type}</div>
                <div class="section-subtitle">{CHART_DESCRIPTIONS[chart_type]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        chart = build_chart(chart_type, top_data)
        if chart is not None:
            st_pyecharts(chart, height="640px", key=f"chart_{chart_type}")

    st.markdown(
        f"""
        <div class="tip-card">
            <b>当前分析链接：</b><br/>
            <a href="{result["url"]}" target="_blank">{result["url"]}</a>
        </div>
        """,
        unsafe_allow_html=True,
    )
