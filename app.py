# -*- coding: utf-8 -*-
import re
from collections import Counter

import jieba
import requests
import streamlit as st
from bs4 import BeautifulSoup
from pyecharts import options as opts
from pyecharts.charts import Bar, Line, Pie, WordCloud, Scatter, Funnel, Radar
from streamlit_echarts import st_pyecharts

st.set_page_config(page_title="文章词频分析", page_icon="📊", layout="wide")

STOP_WORDS = {
    "的", "了", "和", "是", "在", "我", "你", "他", "她", "它", "们",
    "这", "那", "就", "都", "也", "还", "又", "不", "有", "为", "以",
    "及", "与", "或", "而", "但", "如", "如果", "因为", "所以", "对",
    "从", "到", "上", "下", "中", "里", "个", "着", "过", "地", "得",
    "吗", "呢", "吧", "啊", "呀", "哦", "会", "能", "可以", "一个",
    "没有", "我们", "你们", "他们", "这个", "那个", "什么", "怎么",
    "这样", "这种", "这些", "那些", "进行", "通过", "需要", "使用",
    "https", "http", "www", "com", "cn", "html", "div", "span", "href",
    "button", "script", "style", "value", "class", "id", "title", "img",
    "文字", "图片", "文章", "内容", "时间", "来源", "作者", "编辑"
}

jieba.load_userdict(["人工智能", "机器学习", "深度学习", "数据分析", "大数据"])

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def fetch_article_text(url):
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    if response.apparent_encoding:
        response.encoding = response.apparent_encoding

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    return re.sub(r"\s+", " ", text).strip()


def cut_words(text, min_len=2):
    words = []
    for word in jieba.lcut(text):
        word = word.strip()
        if not re.fullmatch(r"[一-龥A-Za-z]+", word):
            continue
        if len(word) < min_len:
            continue
        if word.lower() in STOP_WORDS:
            continue
        words.append(word)
    return words


def get_top_words(words, top_n=20):
    return Counter(words).most_common(top_n)


def build_chart(chart_type, top_data):
    words = [item[0] for item in top_data]
    counts = [item[1] for item in top_data]

    if chart_type == "柱状图":
        return (
            Bar()
            .add_xaxis(words)
            .add_yaxis("词频", counts)
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Top20 词频柱状图"),
                xaxis_opts=opts.AxisOpts(axislabel_opts={"rotate": 45}),
                yaxis_opts=opts.AxisOpts(name="词频"),
                toolbox_opts=opts.ToolboxOpts(),
            )
        )

    if chart_type == "折线图":
        return (
            Line()
            .add_xaxis(words)
            .add_yaxis("词频", counts, is_smooth=True)
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Top20 词频折线图"),
                xaxis_opts=opts.AxisOpts(axislabel_opts={"rotate": 45}),
                yaxis_opts=opts.AxisOpts(name="词频"),
                toolbox_opts=opts.ToolboxOpts(),
            )
        )

    if chart_type == "饼图":
        return (
            Pie()
            .add("", top_data, radius=["0%", "70%"])
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Top20 词频饼图"),
                legend_opts=opts.LegendOpts(type_="scroll", orient="vertical"),
            )
        )

    if chart_type == "词云图":
        return (
            WordCloud()
            .add(series_name="词频", data_pair=top_data, word_size_range=[12, 70])
            .set_global_opts(title_opts=opts.TitleOpts(title="Top20 词云图"))
        )

    if chart_type == "散点图":
        scatter_data = [[i, count, word] for i, (word, count) in enumerate(top_data)]
        return (
            Scatter()
            .add_xaxis(list(range(len(words))))
            .add_yaxis("词频", scatter_data, symbol_size=15)
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Top20 词频散点图"),
                xaxis_opts=opts.AxisOpts(name="排名"),
                yaxis_opts=opts.AxisOpts(name="词频"),
            )
        )

    if chart_type == "漏斗图":
        return (
            Funnel()
            .add("词频", top_data, sort_="descending")
            .set_global_opts(title_opts=opts.TitleOpts(title="Top20 词频漏斗图"))
        )

    if chart_type == "雷达图":
        radar_words = words[:10]
        radar_counts = counts[:10]
        max_count = max(radar_counts) if radar_counts else 1
        schema = [
            opts.RadarIndicatorItem(name=word, max_=max_count)
            for word in radar_words
        ]
        return (
            Radar()
            .add_schema(schema=schema)
            .add("词频", [radar_counts], areastyle_opts=opts.AreaStyleOpts(opacity=0.2))
            .set_global_opts(title_opts=opts.TitleOpts(title="Top10 词频雷达图"))
        )


def main():
    st.title("📰 文章词频分析系统")
    st.caption("输入文章 URL，自动抓取正文、分词、统计词频并可视化。")

    st.sidebar.header("图表设置")
    chart_type = st.sidebar.selectbox(
        "请选择图表类型",
        ["柱状图", "折线图", "饼图", "词云图", "散点图", "漏斗图", "雷达图"],
    )
    filter_stopwords = st.sidebar.checkbox("过滤停用词", value=True)
    min_word_len = st.sidebar.slider("最小词语长度", 1, 4, 2)

    url = st.text_input("请输入文章 URL", placeholder="https://example.com/article.html")

    if st.button("开始分析", type="primary"):
        if not url.strip():
            st.warning("请先输入文章 URL。")
            return

        if not url.startswith(("http://", "https://")):
            st.error("请输入以 http:// 或 https:// 开头的完整网址。")
            return

        try:
            with st.spinner("正在抓取网页内容..."):
                text = fetch_article_text(url)

            if len(text.strip()) < 10:
                st.error("抓取到的正文内容过少。")
                return

            if filter_stopwords:
                words = cut_words(text, min_len=min_word_len)
            else:
                words = []
                for word in jieba.lcut(text):
                    word = word.strip()
                    if re.fullmatch(r"[一-龥A-Za-z]+", word) and len(word) >= min_word_len:
                        words.append(word)

            if not words:
                st.error("没有得到有效词语。")
                return

            top_data = get_top_words(words, 20)

            st.success(f"抓取成功！正文约 {len(text)} 个字符，有效词语 {len(words)} 个。")

            with st.expander("查看抓取到的正文"):
                st.write(text[:5000])

            st.subheader("词频排名前 20 的词汇")
            table_data = [
                {"排名": i + 1, "词语": word, "词频": count}
                for i, (word, count) in enumerate(top_data)
            ]
            st.dataframe(table_data, use_container_width=True)

            st.subheader(f"可视化结果：{chart_type}")
            chart = build_chart(chart_type, top_data)
            st_pyecharts(chart, height="600px")

        except requests.exceptions.RequestException as e:
            st.error(f"网页请求失败：{e}")
        except Exception as e:
            st.error(f"程序运行出错：{e}")


if __name__ == "__main__":
    main()
