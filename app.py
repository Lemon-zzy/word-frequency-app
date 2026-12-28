import re
import time
import jieba
import requests
import pandas as pd
from bs4 import BeautifulSoup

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
    count = {}
    for w in words:
        w = w.strip()
        if len(w) < 2:
            continue
        if not re.search(r"[\u4e00-\u9fa5a-zA-Z0-9]", w):
            continue
        if w in exclude_words:
            continue
        count[w] = count.get(w, 0) + 1
    filtered = {k: v for k, v in count.items() if v >= min_freq}
    sorted_items = sorted(filtered.items(), key=lambda x: x[1], reverse=True)
    return sorted_items


st.markdown("""
<div class="hero-banner">
    <h1>📊 文章词频分析系统</h1>
    <p>输入网页链接，自动抓取正文、中文分词、词频统计，使用原生Streamlit图表展示</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ 分析设置")
    min_freq = st.slider("最低词频", min_value=1, max_value=20, value=2)
    exclude_input = st.text_input("排除关键词（空格隔开）", placeholder="例如：一个 我们 可以")
    st.divider()
    with st.container(border=True):
        st.subheader("📖 使用说明")
        st.write("1. 填入网页链接\n2. 调整参数\n3. 点击开始分析\n4. 查看结果与图表")

with st.container(border=True):
    url = st.text_input("文章链接", placeholder="https://www.runoob.com/python3/python3-tutorial.html")
    col_a, col_b = st.columns(2)
    with col_a:
        run_btn = st.button("🚀 开始分析", type="primary")
    with col_b:
        clear_btn = st.button("🧹 清空结果")

if clear_btn:
    st.session_state.clear()
    st.rerun()

if run_btn:
    if not url:
        st.error("请输入网页链接！")
    elif not url.startswith(("http://", "https://")):
        st.error("链接需要以 http:// 或 https:// 开头")
    else:
        start = time.time()
        with st.spinner("正在抓取网页、分词统计……"):
            try:
                text = fetch_web_text(url)
                exclude_list = exclude_input.split() if exclude_input else []
                word_freq = analyze_word_frequency(text, min_freq, exclude_list)
                cost = round(time.time() - start, 2)
                st.session_state["text"] = text
                st.session_state["word_freq"] = word_freq
                st.session_state["cost"] = cost
                st.success(f"✅ 分析完成，耗时 {cost} 秒")
            except Exception as e:
                st.error(f"❌ 失败：{e}")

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
            st.metric("不同关键词数量", len(wf))
        with c4:
            st.metric("耗时(秒)", cost)

    with st.expander("📄 查看抓取到的正文"):
        st.text_area("正文", text, height=300)

    df = pd.DataFrame(wf[:20], columns=["关键词", "词频"])
    with st.container(border=True):
        st.subheader("🏆 Top20 词频表")
        st.dataframe(df, use_container_width=True, hide_index=True)
        csv_data = df.to_csv(index=False, encoding="utf-8-sig")
        st.download_button("📥 下载词频CSV", csv_data, "word_frequency_top20.csv", "text/csv")

    with st.container(border=True):
        st.subheader("📈 词频柱状图（原生）")
        st.bar_chart(df, x="关键词", y="词频", use_container_width=True)

else:
    st.markdown("""
    <div class="empty-tip">
        <h3>🔍 暂无分析结果</h3>
        <p>输入网页链接，点击开始分析，自动生成词频图表</p>
    </div>
    """, unsafe_allow_html=True)
