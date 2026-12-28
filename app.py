import re
import time
import jieba
import requests
import streamlit as st
from bs4 import BeautifulSoup
from pyecharts import options as opts
from pyecharts.charts import Bar, WordCloud, Line, Pie, Scatter, Radar, HeatMap
from pyecharts.commons.utils import JsCode
from streamlit_echarts import st_pyecharts


# ============================================================
# 页面基础配置
# ============================================================
st.set_page_config(
    page_title="文章词频分析系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 自定义 CSS：整体视觉优化
# ============================================================
def apply_custom_style():
    st.markdown(
        """
        <style>
        /* 隐藏 Streamlit 默认菜单和底部水印 */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}

        /* 页面背景 */
        body {
            background: linear-gradient(135deg, #f0f4ff 0%, #f8f9ff 100%);
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
                         "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
            color: #1f2937;
        }

        /* 主容器 */
        .block-container {
            padding-top: 24px;
            padding-bottom: 32px;
        }

        /* 渐变英雄区 */
        .hero {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #2563eb 100%);
            border-radius: 24px;
            padding: 40px 48px;
            color: #ffffff;
            box-shadow: 0 20px 45px rgba(79, 70, 229, 0.25);
            margin-bottom: 28px;
            position: relative;
            overflow: hidden;
        }
        .hero::before {
            content: "";
            position: absolute;
            top: -80px;
            right: -80px;
            width: 260px;
            height: 260px;
            background: radial-gradient(circle, rgba(255,255,255,0.18), rgba(255,255,255,0));
            border-radius: 50%;
        }
        .hero::after {
            content: "";
            position: absolute;
            bottom: -100px;
            left: -60px;
            width: 220px;
            height: 220px;
            background: radial-gradient(circle, rgba(255,255,255,0.12), rgba(255,255,255,0));
            border-radius: 50%;
        }
        .hero h1 {
            font-size: 34px;
            font-weight: 800;
            margin-bottom: 10px;
            letter-spacing: 0.5px;
            position: relative;
            z-index: 1;
        }
        .hero p {
            font-size: 16px;
            opacity: 0.92;
            max-width: 720px;
            line-height: 1.7;
            position: relative;
            z-index: 1;
        }

        /* 白色卡片 */
        .card {
            background: #ffffff;
            border-radius: 20px;
            padding: 28px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.06);
            border: 1px solid #eef1f6;
            margin-bottom: 24px;
        }
        .card-title {
            font-size: 18px;
            font-weight: 700;
            color: #111827;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .card-title::before {
            content: "";
            width: 5px;
            height: 18px;
            background: linear-gradient(180deg, #4f46e5, #2563eb);
            border-radius: 3px;
        }

        /* 指标卡 */
        .metric-card {
            background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
            border: 1px solid #eef1f6;
            border-radius: 18px;
            padding: 22px 20px;
            text-align: center;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.04);
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }
        .metric-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 14px 30px rgba(79, 70, 229, 0.12);
        }
        .metric-label {
            font-size: 13px;
            color: #6b7280;
            margin-bottom: 8px;
        }
        .metric-value {
            font-size: 28px;
            font-weight: 800;
            background: linear-gradient(135deg, #4f46e5, #2563eb);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        /* 按钮样式 */
        .stButton > button {
            background: linear-gradient(135deg, #4f46e5, #2563eb);
            color: #ffffff;
            border-radius: 12px;
            padding: 10px 28px;
            font-weight: 700;
            border: none;
            box-shadow: 0 10px 24px rgba(79, 70, 229, 0.28);
            transition: all 0.25s ease;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 14px 30px rgba(79, 70, 229, 0.35);
        }
        .stButton > button:active {
            transform: translateY(0);
        }

        /* 次按钮 */
        .secondary > button {
            background: #ffffff;
            color: #4f46e5;
            border: 1px solid #d1d5db;
            box-shadow: none;
        }
        .secondary > button:hover {
            background: #f5f7ff;
            border-color: #4f46e5;
        }

        /* 输入框 */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {
            border-radius: 12px;
            border: 1px solid #d1d5db;
            padding: 12px 16px;
            font-size: 14px;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {
            border-color: #4f46e5;
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12);
        }

        /* 侧边栏 */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f8f9ff 0%, #ffffff 100%);
            border-right: 1px solid #eef1f6;
        }
        [data-testid="stSidebar"] h2 {
            color: #111827;
            font-size: 18px;
            font-weight: 800;
            margin-bottom: 18px;
        }

        /* 空状态 / 提示状态 */
        .empty-state {
            background: #f8f9ff;
            border: 1px dashed #c7d2fe;
            border-radius: 18px;
            padding: 40px;
            text-align: center;
            color: #6366f1;
        }
        .success-box {
            background: linear-gradient(135deg, #ecfdf5, #f0fdf4);
            border-left: 5px solid #10b981;
            padding: 16px 20px;
            border-radius: 12px;
            color: #065f46;
        }
        .error-box {
            background: linear-gradient(135deg, #fef2f2, #fff1f2);
            border-left: 5px solid #ef4444;
            padding: 16px 20px;
            border-radius: 12px;
            color: #991b1b;
        }
        .info-box {
            background: linear-gradient(135deg, #eff6ff, #f0f9ff);
            border-left: 5px solid #3b82f6;
            padding: 16px 20px;
            border-radius: 12px;
            color: #1e40af;
        }

        /* 表格 */
        [data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid #eef1f6;
        }

        /* 图表说明卡片 */
        .chart-note {
            background: #ffffff;
            border-radius: 16px;
            padding: 18px;
            border: 1px solid #eef1f6;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.04);
        }
        .chart-note h4 {
            color: #4f46e5;
            margin-bottom: 8px;
            font-size: 15px;
        }
        .chart-note p {
            color: #4b5563;
            font-size: 13px;
            line-height: 1.7;
            margin: 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 工具函数
# ============================================================
def fetch_web_text(url: str) -> str:
    """抓取网页正文文本。"""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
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
    """中文分词并统计词频。"""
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
        if word in result:
            result[word] += 1
        else:
            result[word] = 1

    filtered = {k: v for k, v in result.items() if v >= min_freq}
    sorted_items = sorted(filtered.items(), key=lambda x: x[1], reverse=True)
    return sorted_items


def build_bar_chart(words: list):
    """生成柱状图。"""
    top_words = words[:20]
    names = [item[0] for item in top_words]
    counts = [item[1] for item in top_words]

    bar = (
        Bar()
        .add_xaxis(names)
        .add_yaxis(
            "词频",
            counts,
            itemstyle_opts=opts.ItemStyleOpts(
                color=JsCode(
                    "new echarts.graphic.LinearGradient(0, 0, 0, 1, "
                    "[{offset: 0, color: '#4f46e5'}, {offset: 1, color: '#2563eb'}])"
                )
            ),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(
                title="Top 20 词频柱状图", subtitle="关键词出现次数排名"
            ),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=25)),
            yaxis_opts=opts.AxisOpts(name="出现次数"),
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
        )
    )
    return bar


def build_wordcloud_chart(words: list):
    """生成词云图。"""
    top_words = words[:80]
    data = [{"name": k, "value": v} for k, v in top_words]

    wordcloud = (
        WordCloud()
        .add(
            "",
            data,
            shape="circle",
            word_size_range=[18, 96],
            textstyle_opts=opts.TextStyleOpts(
                color=JsCode(
                    "function(){"
                    "var colors = ['#4f46e5','#2563eb','#7c3aed','#10b981','#f59e0b','#ef4444'];"
                    "return colors[Math.floor(Math.random()*colors.length)];"
                    "}"
                )
            ),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(
                title="关键词词云图", subtitle="词频越高，字体越大"
            )
        )
    )
    return wordcloud


def build_line_chart(words: list):
    """生成折线图。"""
    top_words = words[:20]
    names = [item[0] for item in top_words]
    counts = [item[1] for item in top_words]

    line = (
        Line()
        .add_xaxis(names)
        .add_yaxis(
            "词频",
            counts,
            symbol="circle",
            itemstyle_opts=opts.ItemStyleOpts(color="#10b981"),
            linestyle_opts=opts.LineStyleOpts(width=3),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="词频趋势图", subtitle="Top 20 关键词变化趋势"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=25)),
            yaxis_opts=opts.AxisOpts(name="出现次数"),
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
        )
    )
    return line


def build_pie_chart(words: list):
    """生成饼图。"""
    top_words = words[:12]
    data = [list(item) for item in top_words]

    pie = (
        Pie()
        .add(
            "",
            data,
            radius=["40%", "65%"],
            itemstyle_opts=opts.ItemStyleOpts(
                border_color="#fff", border_width=2
            ),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="词频占比饼图"),
            legend_opts=opts.LegendOpts(orient="vertical", pos_left="5%"),
            tooltip_opts=opts.TooltipOpts(trigger="item"),
        )
    )
    return pie


def build_scatter_chart(words: list):
    """生成散点图。"""
    top_words = words[:30]
    data = [[i + 1, v] for i, (_, v) in enumerate(top_words)]

    scatter = (
        Scatter()
        .add_xaxis([str(i + 1) for i in range(len(top_words))])
        .add_yaxis(
            "词频",
            data,
            itemstyle_opts=opts.ItemStyleOpts(color="#f59e0b"),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="词频散点图", subtitle="排名与频次分布"),
            xaxis_opts=opts.AxisOpts(name="排名"),
            yaxis_opts=opts.AxisOpts(name="出现次数"),
            tooltip_opts=opts.TooltipOpts(trigger="item"),
        )
    )
    return scatter


def build_radar_chart(words: list):
    """生成雷达图。"""
    top_words = words[:6]
    names = [item[0] for item in top_words]
    max_value = max(item[1] for item in top_words) if top_words else 1

    radar = (
        Radar()
        .add_schema(
            schema=[opts.RadarIndicatorItem(name=n, max=max_value) for n in names]
        )
        .add(
            "词频",
            [[item[1] for item in top_words]],
            color="#ef4444",
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="核心关键词雷达图")
        )
    )
    return radar


def build_heatmap_chart(words: list):
    """生成热力图。"""
    top_words = words[:20]
    data = [[i % 5, i // 5, v] for i, (_, v) in enumerate(top_words)]

    heatmap = (
        HeatMap()
        .add_xaxis([str(i) for i in range(5)])
        .add_yaxis(
            "词频",
            [str(i) for i in range(4)],
            data,
            label_opts=opts.LabelOpts(is_show=False),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="词频热力图"),
            visualmap_opts=opts.VisualMapOpts(
                min_=0, max_=max(v for _, v in top_words), range_color=["#e0e7ff", "#4f46e5"]
            ),
        )
    )
    return heatmap


# ============================================================
# 主界面
# ============================================================
apply_custom_style()

# 顶部英雄区
st.markdown(
    """
    <div class="hero">
        <h1>📊 文章词频分析系统</h1>
        <p>输入网页链接，自动抓取正文内容，完成中文分词、词频统计与可视化展示。
           支持柱状图、词云图、折线图、饼图、散点图、雷达图和热力图，帮助你快速发现文章核心主题。</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 输入区卡片
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="card-title">文章链接</div>', unsafe_allow_html=True)

url = st.text_input(
    "请输入网页地址",
    placeholder="例如：https://www.runoob.com/python3/python3-tutorial.html",
    label_visibility="collapsed",
)

col1, col2, col3 = st.columns([1, 1, 5])
with col1:
    analyze_button = st.button("🚀 开始分析", type="primary")
with col2:
    clear_button = st.button("🧹 清空结果", key="clear", help="清空当前分析结果")
st.markdown("</div>", unsafe_allow_html=True)

# 侧边栏：分析设置
with st.sidebar:
    st.markdown("## ⚙️ 分析设置")

    min_freq = st.slider(
        "最低词频",
        min_value=1,
        max_value=20,
        value=2,
        step=1,
        help="只统计出现次数大于等于该值的关键词。",
    )

    exclude_input = st.text_input(
        "排除关键词",
        placeholder="例如：一个 我们 可以",
        help="输入不希望统计的词，多个词用空格分隔。",
    )

    chart_type = st.selectbox(
        "选择图表类型",
        [
            "柱状图",
            "词云图",
            "折线图",
            "饼图",
            "散点图",
            "雷达图",
            "热力图",
        ],
    )

    st.markdown("---")
    st.markdown("### 📖 使用说明")
    st.info(
        "1. 输入静态网页链接；\n"
        "2. 设置最低词频和排除词；\n"
        "3. 点击“开始分析”；\n"
        "4. 在右侧切换图表查看结果。"
    )

# 清空结果
if clear_button:
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

# 开始分析
if analyze_button:
    if not url:
        st.markdown('<div class="error-box">❌ 请输入文章链接。</div>', unsafe_allow_html=True)
    elif not url.startswith("http://") and not url.startswith("https://"):
        st.markdown(
            '<div class="error-box">❌ 链接格式不正确，请输入以 http:// 或 https:// 开头的地址。</div>',
            unsafe_allow_html=True,
        )
    else:
        start_time = time.time()

        with st.spinner("正在抓取网页并分析词频，请稍候……"):
            try:
                text = fetch_web_text(url)
                exclude_words = exclude_input.split() if exclude_input else []
                word_freq = analyze_word_frequency(text, min_freq, exclude_words)
                cost_time = round(time.time() - start_time, 2)

                st.session_state["text"] = text
                st.session_state["word_freq"] = word_freq
                st.session_state["cost_time"] = cost_time
                st.session_state["url"] = url

                st.markdown(
                    f'<div class="success-box">✅ 分析完成！共获取 {len(text)} 个字符，'
                    f'耗时 {cost_time} 秒。</div>',
                    unsafe_allow_html=True,
                )
            except requests.exceptions.Timeout:
                st.markdown(
                    '<div class="error-box">❌ 网页请求超时，请稍后重试。</div>',
                    unsafe_allow_html=True,
                )
            except requests.exceptions.RequestException as e:
                st.markdown(
                    f'<div class="error-box">❌ 网页抓取失败：{e}</div>',
                    unsafe_allow_html=True,
                )
            except Exception as e:
                st.markdown(
                    f'<div class="error-box">❌ 分析过程出现错误：{e}</div>',
                    unsafe_allow_html=True,
                )

# 结果展示区
if "word_freq" in st.session_state and st.session_state["word_freq"]:
    word_freq = st.session_state["word_freq"]
    text = st.session_state["text"]
    cost_time = st.session_state["cost_time"]

    # 指标卡
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">分析概览</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">正文字符数</div>
                <div class="metric-value">{len(text)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">有效词数</div>
                <div class="metric-value">{sum(v for _, v in word_freq)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">关键词数</div>
                <div class="metric-value">{len(word_freq)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">分析耗时</div>
                <div class="metric-value">{cost_time}s</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    # 正文折叠区
    with st.expander("📄 查看抓取到的正文内容"):
        st.text_area("正文内容", text, height=300)

    # 词频表与下载
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">词频排名 Top 20</div>', unsafe_allow_html=True)

    import pandas as pd

    top20 = word_freq[:20]
    df = pd.DataFrame(top20, columns=["关键词", "词频"])
    df.insert(0, "排名", range(1, len(df) + 1))

    st.dataframe(df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="📥 下载 Top 20 词频表",
        data=csv,
        file_name="word_frequency_top20.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # 图表区
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">词频可视化</div>', unsafe_allow_html=True)

    if chart_type == "柱状图":
        chart = build_bar_chart(word_freq)
        note = "柱状图适合展示 Top 关键词的频次差距，能快速定位文章中最突出的词汇。"
    elif chart_type == "词云图":
        chart = build_wordcloud_chart(word_freq)
        note = "词云图通过字体大小表现词频高低，适合快速浏览文章核心主题。"
    elif chart_type == "折线图":
        chart = build_line_chart(word_freq)
        note = "折线图适合观察关键词频次的递减趋势，判断头部关键词是否具有明显优势。"
    elif chart_type == "饼图":
        chart = build_pie_chart(word_freq)
        note = "饼图适合展示前 12 个高频词的占比关系，帮助理解关键词结构。"
    elif chart_type == "散点图":
        chart = build_scatter_chart(word_freq)
        note = "散点图适合观察排名与频次的分布关系，频次越高的点越靠近左上角。"
    elif chart_type == "雷达图":
        chart = build_radar_chart(word_freq)
        note = "雷达图适合对比核心关键词的强弱关系，适合展示主题集中度。"
    else:
        chart = build_heatmap_chart(word_freq)
        note = "热力图通过颜色深浅表达频次高低，适合展示关键词分布密度。"

    st_pyecharts(chart, height="460px")

    st.markdown(
        f"""
        <div class="chart-note">
            <h4>📌 当前图表说明</h4>
            <p>{note}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

else:
    st.markdown(
        """
        <div class="empty-state">
            <h3>🔍 暂无分析结果</h3>
            <p>请输入网页链接并点击“开始分析”，系统将自动抓取正文并展示词频统计结果。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
