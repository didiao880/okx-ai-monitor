import streamlit as st
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

st.set_page_config(
    page_title="OKX AI热点监控",
    page_icon="₿",
    layout="wide"
)

st.title("🚀 OKX AI 热点监控系统")
st.caption("实时行情 · 行业新闻 · 人工审核发布")

# 监控币种
COINS = ["BTC-USDT", "ETH-USDT", "OKB-USDT"]

@st.cache_data(ttl=30)
def get_market():
    results = []
    for coin in COINS:
        try:
            url = "https://www.okx.com/api/v5/market/ticker"
            r = requests.get(
                url,
                params={"instId": coin},
                timeout=10
            )
            data = r.json()["data"][0]
            last = float(data["last"])
            opening = float(data["open24h"])
            change = (last / opening - 1) * 100
            results.append({
                "币种": coin,
                "最新价格": last,
                "24小时涨跌": change
            })
        except Exception:
            results.append({
                "币种": coin,
                "最新价格": None,
                "24小时涨跌": None
            })
    return results

# 行情展示
st.subheader("📊 实时行情")
if st.button("刷新行情"):
    st.cache_data.clear()

market = get_market()

cols = st.columns(3)
for col, item in zip(cols, market):
    with col:
        st.metric(
            item["币种"],
            f'{item["最新价格"]:,.4f}' if item["最新价格"] is not None else "暂不可用",
            f'{item["24小时涨跌"]:.2f}%' if item["24小时涨跌"] is not None else None
        )

st.divider()

# 新闻抓取
st.subheader("📰 加密货币行业热点")

RSS_URLS = [
    "https://cointelegraph.com/rss",
    "https://www.coindesk.com/arc/outboundfeeds/rss/"
]

KEYWORDS = [
    "Bitcoin", "BTC", "Ethereum", "ETH",
    "OKB", "OKX", "crypto", "ETF",
    "regulation", "Fed", "altcoin"
]

def get_news():
    news = []
    for url in RSS_URLS:
        try:
            response = requests.get(
                url,
                timeout=15,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            root = ET.fromstring(response.content)

            for item in root.findall(".//item"):
                title = item.findtext("title", "")
                link = item.findtext("link", "")
                pubdate = item.findtext("pubDate", "")

                if title and any(
                    word.lower() in title.lower()
                    for word in KEYWORDS
                ):
                    news.append({
                        "title": title,
                        "link": link,
                        "date": pubdate
                    })
        except Exception:
            continue

    # 去重
    unique = {}
    for item in news:
        unique[item["link"]] = item

    return list(unique.values())[:30]

if st.button("抓取最新热点"):
    st.cache_data.clear()

news = get_news()

if news:
    for i, item in enumerate(news, 1):
        st.markdown(f"**{i}. {item['title']}**")
        st.caption(item["date"])
        st.markdown(f"[查看原文]({item['link']})")
        st.divider()
else:
    st.warning("暂时没有获取到新闻，请稍后刷新。")

# 人工审核区
st.subheader("✍️ 动态文案审核区")
st.info("下一阶段将接入AI分析，自动生成每日精选3篇投资观点，由你审核后发布。")

st.text_area(
    "文案编辑区",
    placeholder="AI生成的行情分析文案将在这里显示……",
    height=180
)

st.caption(
    "系统更新时间：" +
    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
)

st.caption("行情和新闻仅供信息参考，不构成投资建议。")
