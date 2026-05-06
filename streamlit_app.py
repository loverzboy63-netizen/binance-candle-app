import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Binance Candle App", layout="wide", initial_sidebar_state="collapsed")

st.title("📊 Binance Previous Candle Levels")
st.markdown("**Direct Binance API** — Koi bhi coin select karo")

coin = st.selectbox("Coin Choose Karo", 
    ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT"], index=0)

timeframes = {"1H": "1h", "4H": "4h", "1D": "1d", "3D": "3d", "1W": "1w"}

def get_data(symbol, interval):
    try:
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=3"
        data = requests.get(url, timeout=10).json()
        prev = data[-2]
        o = float(prev[1])
        h = float(prev[2])
        l = float(prev[3])
        c = float(prev[4])
        return {
            "Timeframe": interval.upper(),
            "Previous High": round(h, 2),
            "Body Top": round(max(o, c), 2),
            "Body Bottom": round(min(o, c), 2),
            "Previous Low": round(l, 2)
        }
    except:
        return None

if st.button("🔄 Fetch Latest Data", use_container_width=True):
    with st.spinner("Binance se data la raha hoon..."):
        try:
            current_price = float(requests.get(f"https://api.binance.com/api/v3/ticker/price?symbol={coin}").json()["price"])
            
            rows = []
            for name, iv in timeframes.items():
                row = get_data(coin, iv)
                if row:
                    rows.append(row)
            
            df = pd.DataFrame(rows)
            
            st.success(f"✅ {coin} | Current Price: **${current_price:,.2f}**")
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            st.markdown("### 📌 Key Levels")
            st.write(f"**Nearest Resistance:** {df.iloc[2]['Previous High']}")
            st.write(f"**Strong Support:** {df.iloc[2]['Body Top']}")
        except:
            st.error("Data nahi aa raha. Internet check karo aur dubara try karo.")
