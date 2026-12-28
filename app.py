import re
import time
import jieba
import requests
import pandas as pd
import streamlit as st
from bs4 import BeautifulSoup
from pyecharts import options as opts
from pyecharts.charts import Bar, WordCloud, Line, Pie, Scatter, Radar, HeatMap
from streamlit_echarts import st_pyecharts

st.set_page_config(
    page_title="文章词频分析系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.hero-banner{
    background: linear-gradient(135deg, #6366f1, #3b82f6);
    color:white;
    padding:36px 40px;
    border-radius:24px;
    margin-bottom:24px;
}
.hero-banner h1{margin:0 0 8px 0; font-size:32px;}
.hero-banner p{opacity:0.9; line-height:1.6; margin:0;}
.empty-tip{
    background:#f8faff;
    border:1px dashed #c7d2fe;
    border-radius:16px;
    padding:32px;
    text-align:center;
    color:#6366f1;
}
</style>
""", unsafe_allow_html=True)


def fetch_web_text(url: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    text = re.sub(r"\n\s*\n+", "\n", text).strip()
    return text


def analyze_word_frequency(text: str, min_freq: int, exclude_words: list):
    words = jieba.lcut(text)
    result = {}
    for word in words:
        word = word.strip()
        if len(word) < 2:
            continue
        if not re.search(r"[\u4e00-\u9fa5A-Za-z0-9]", word):
            continue
        if word in exclude_words:
            continue
        result[word] = result.get(word, 0) + 1
    filtered = {k: v for k, v in result.items() if v >= min_freq}
    sorted_items = sorted(filtered.items(), key=lambda x: x[1], reverse=True)
    return sorted_items


def build_bar_chart(words: list):
    top_words = words[:20]
    names = [item[0] for item in top_words]
    counts = [item[1] for item in top_words]
    bar = (
        Bar()
        .add_xaxis(names)
        .add_yaxis("词频", counts, itemstyle_opts=opts.ItemStyleOpts(color="#6366f1"))
        .set_global_opts(
            title_opts=opts.TitleOpts(title="Top 20 词频柱状图"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=25)),
            yaxis_opts=opts.AxisOpts(name="出现次数"),
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
        )
    )
    return bar


def build_wordcloud_chart(words: list):
    top_words = words[:80]
    data = [{"name": k, "value": v} for k, v in top_words]
    wc = (
        WordCloud()
        .add("", data, shape="circle", word_size_range=[18, 96])
        .set_global_opts(title_opts=opts.TitleOpts(title="关键词词云图"))
    )
    return wc


def build_line_chart(words: list):
    top_words = words[:20]
    names = [item[0] for item in top_words]
    counts = [item[1] for item in top_words]
    line = (
        Line()
        .add_xaxis(names)
        .add_yaxis("词频", counts, symbol="circle", itemstyle_opts=opts.ItemStyleOpts(color="#10b981"))
        .set_global_opts(
            title_opts=opts.TitleOpts(title="词频趋势图"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=25)),
            yaxis_opts=opts.AxisOpts(name="出现次数"),
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
        )
    )
    return line


def build_pie_chart(words: list):
    top_words = words[:12]
    data = [list(item) for item in top_words]
    pie = (
        Pie()
        .add("", data, radius=["40%", "65%"])
        .set_global_opts(title_opts=opts.TitleOpts(title="词频占比饼图"), tooltip_opts=opts.TooltipOpts(trigger="item"))
    )
    return pie


def build_scatter_chart(words: list):
    top_words = words[:30]
    data = [[i + 1, v] for i, (_, v) in enumerate(top_words)]
    scatter = (
        Scatter()
        .add_xaxis([str(i + 1) for i in range(len(top_words))])
        .add_yaxis("词频", data, itemstyle_opts=opts.ItemStyleOpts(color="#f59e0b"))
        .set_global_opts(
            title_opts=opts.TitleOpts(title="词频散点图"),
            xaxis_opts=opts.AxisOpts(name="排名"),
            yaxis_opts=opts.AxisOpts(name="出现次数"),
            tooltip_opts=opts.TooltipOpts(trigger="item"),
        )
    )
    return scatter


def build_radar_chart(words: list):
    top_words = words[:6]
    names = [item[0] for item in top_words]
    max_val = max(v for _, v in top_words) if top_words else 1
    radar = (
        Radar()
        .add_schema(schema=[opts.RadarIndicatorItem(name=n, max=max_val) for n in names])
        .add("词频", [[item[1] for item in top_words]], color="#ef4444")
        .set_global_opts(title_opts=opts.TitleOpts(title="核心关键词雷达图"))
    )
    return radar


def build_heatmap_chart(words: list):
    top_words = words[:20]
    data = [[i % 5, i // 5, v] for i, (_, v) in enumerate(top_words)]
    hm = (
        HeatMap()
        .add_xaxis([str(i) for i in range(5)])
        .add_yaxis("词频", [str(i) for i in range(4)], data)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="词频热力图"),
            visualmap_opts=opts.VisualMapOpts(min_=0, max_=max(v for _, v in top_words), range_color=["#e0e7ff", "#6366f1"]),
        )
    )
    return hm


st.markdown("""
<div class="hero-banner">
    <h1>📊 文章词频分析系统</h1>
    <p>输入网页链接，自动抓取正文、中文分词、词频统计与可视化。支持柱状图、词云图、折线图、饼图、散点图、雷达图、热力图。</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ 分析设置")
    min_freq = st.slider("最低词频", min_value=1, max_value=20, value=2)
    exclude_input = st.text_input("排除关键词（空格隔开）", placeholder="例如：一个 我们 可以")
    chart_type = st.selectbox("图表类型", ["柱状图", "词云图", "折线图", "饼图", "散点图", "雷达图", "热力图"])
    st.divider()
    with st.container(border=True):
        st.subheader("📖 使用说明")
        st.write("1. 填入静态网页链接\n2. 调整参数\n3. 点击开始分析\n4. 查看图表与词频表")

with st.container(border=True):
    url = st.text_input("文章链接", placeholder="https://www.runoob.com/python3/python3-tutorial.html")
    col_a, col_b = st.columns([1, 1])
    with col_a:
        run_btn = st.button("🚀 开始分析", type="primary")
    with col_b:
        clear_btn = st.button("🧹 清空结果")

if clear_btn:
    st.session_state.clear()
    st.rerun()

if run_btn:
    if not url:
        st.error("请输入文章链接！")
    elif not url.startswith(("http://", "https://")):
        st.error("链接必须以 http:// 或 https:// 开头")
    else:
        start = time.time()
        with st.spinner("正在抓取、分词统计……"):
            try:
                text = fetch_web_text(url)
                exclude_list = exclude_input.split() if exclude_input else []
                word_freq = analyze_word_frequency(text, min_freq, exclude_list)
                cost = round(time.time() - start, 2)
                st.session_state["text"] = text
                st.session_state["word_freq"] = word_freq
                st.session_state["cost"] = cost
                st.success(f"✅ 分析完成！耗时 {cost} 秒")
            except Exception as e:
                st.error(f"❌ 抓取失败：{e}")

if "word_freq" in st.session_state and st.session_state["word_freq"]:
    wf = st.session_state["word_freq"]
    text = st.session_state["text"]
    cost = st.session_state["cost"]

    with st.container(border=True):
        st.subheader("📋 分析概览")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("正文字符数", len(text))
        with c2:
            st.metric("有效词总频次", sum(v for _, v in wf))
        with c3:
            st.metric("筛选后关键词数量", len(wf))
        with c4:
            st.metric("分析耗时(s)", cost)

    with st.expander("📄 查看抓取到的正文"):
        st.text_area("正文", text, height=300)

    with st.container(border=True):
        st.subheader("🏆 Top 20 词频排名")
        df = pd.DataFrame(wf[:20], columns=["关键词", "词频"])
        df.insert(0, "排名", range(1, len(df) + 1))
        st.dataframe(df, use_container_width=True, hide_index=True)
        csv_data = df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button("📥 下载 CSV 词频表", csv_data, "word_frequency_top20.csv", "text/csv")

    with st.container(border=True):
        st.subheader("📈 可视化图表")
        if chart_type == "柱状图":
            chart = build_bar_chart(wf)
        elif chart_type == "词云图":
            chart = build_wordcloud_chart(wf)
        elif chart_type == "折线图":
            chart = build_line_chart(wf)
        elif chart_type == "饼图":
            chart = build_pie_chart(wf)
        elif chart_type == "散点图":
            chart = build_scatter_chart(wf)
        elif chart_type == "雷达图":
            chart = build_radar_chart(wf)
        else:
            chart = build_heatmap_chart(wf)
        st_pyecharts(chart, height="460px")

else:
    st.markdown("""
    <div class="empty-tip">
        <h3>🔍 暂无分析结果</h3>
        <p>输入网页链接，点击开始分析，自动生成词频图表</p>
    </div>
    """, unsafe_allow_html=True)
