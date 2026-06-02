import streamlit as st
import ccxt
import pandas as pd
import time

# 1. 頁面設定 (響應式 + 深色模式)
st.set_page_config(page_title="CONTRACT HUNTER v8.6", layout="wide")

# 2. 注入 CSS 樣式 (重現 Contract Hunter 的外觀)
st.markdown("""
    <style>
        .stApp { background-color: #05080E; color: #d1d5db; font-family: 'Share Tech Mono', monospace; }
        .tech-card { background: #0A101D; border: 1px solid #1f2937; padding: 20px; border-radius: 8px; margin-bottom: 10px; }
        .text-green { color: #10b981 !important; font-weight: bold; }
        .text-red { color: #ef4444 !important; font-weight: bold; }
        .stSidebar { background-color: #070c12; }
    </style>
""", unsafe_allow_html=True)

# 3. 初始化交易所
if 'exchange' not in st.session_state:
    st.session_state.exchange = ccxt.okx()

# 4. 資料抓取引擎 (快取 2 秒以保護 API)
@st.cache_data(ttl=2)
def get_market_data():
    try:
        tickers = st.session_state.exchange.fetch_tickers()
        data = []
        for s, t in tickers.items():
            if '/USDT' in s and t.get('quoteVolume', 0) > 1000000:
                data.append({
                    'symbol': s.replace('/USDT', ''),
                    'price': float(t['last']),
                    'change': float(t['percentage']),
                    'vol': float(t['quoteVolume'])
                })
        return pd.DataFrame(data).sort_values('change', ascending=False)
    except:
        return pd.DataFrame()

# 5. AI 決策邏輯 (計算 SL/TP)
def ai_strategy(price, change):
    # 波動 > 3% 為異常訊號
    if change > 3:
        return "🔥 強勢多頭", price * 0.985, price * 1.045, "green"
    elif change < -3:
        return "🧊 強勢空頭", price * 1.015, price * 0.955, "red"
    else:
        return "⚪ 盤整觀望", None, None, "gray"

# 6. 介面呈現
st.title("🚀 CONTRACT HUNTER v8.6 // AI 監控終端")

df = get_market_data()

# 側邊欄：市場清單
with st.sidebar:
    st.header("🔥 即時異常池")
    for _, row in df.head(10).iterrows():
        color = "text-green" if row['change'] > 0 else "text-red"
        st.markdown(f"**{row['symbol']}** <span class='{color}'>{row['change']:.2f}%</span>", unsafe_allow_html=True)

# 主區域
if not df.empty:
    selected_symbol = st.selectbox("選擇分析標的", df['symbol'].tolist())
    coin = df[df['symbol'] == selected_symbol].iloc[0]
    
    direction, sl, tp, color = ai_strategy(coin['price'], coin['change'])
    
    st.markdown(f"<div class='tech-card'><h3>{selected_symbol} 市場數據</h3>", unsafe_allow_html=True)
    st.metric("當前價格", f"${coin['price']:.4f}")
    
    st.markdown(f"### AI 決策: <span class='text-{color}'>{direction}</span>", unsafe_allow_html=True)
    
    if sl:
        c1, c2 = st.columns(2)
        c1.error(f"止損 (SL): {sl:.4f}")
        c2.success(f"止盈 (TP): {tp:.4f}")
    st.markdown("</div>", unsafe_allow_html=True)

# 自動刷新
time.sleep(2)
st.rerun()