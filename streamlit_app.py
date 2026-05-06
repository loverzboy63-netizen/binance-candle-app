import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(page_title="Binance Candle Levels", layout="wide")

st.title("📊 Binance Previous Candle Levels")
st.markdown("**Direct Binance Data** — Mobile Friendly")

coin = st.selectbox("Coin Choose Karo", 
    ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT"], index=0)

timeframes = {"1H": "1h", "4H": "4h", "1D": "1d", "3D": "3d", "1W": "1w"}

def get_data(symbol, interval):
    endpoints = [
        f"https://data.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=2",
        f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=2"
    ]
    for url in endpoints:
        try:
            resp = requests.get(url, timeout=12)
            if resp.status_code == 200:
                data = resp.json()
                if data and len(data) >= 2:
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
            continue
    return None

if st.button("🔄 Fetch Latest Data", use_container_width=True, type="primary"):
    with st.spinner("Data la raha hoon..."):
        try:
            # Current Price
            price_endpoints = [
                f"https://data.binance.com/api/v3/ticker/price?symbol={coin}",
                f"https://api.binance.com/api/v3/ticker/price?symbol={coin}"
            ]
            current_price = None
            for purl in price_endpoints:
                try:
                    resp = requests.get(purl, timeout=10)
                    if resp.status_code == 200:
                        current_price = float(resp.json()["price"])
                        break
                except:
                    continue

            rows = []
            for name, iv in timeframes.items():
                row = get_data(coin, iv)
                if row:
                    rows.append(row)
                time.sleep(0.4)

            if rows:
                df = pd.DataFrame(rows)
                st.success(f"✅ **{coin}** | Current Price: **${current_price:,.2f}**" if current_price else f"✅ **{coin}**")
                st.dataframe(df, use_container_width=True, hide_index=True)

                st.markdown("### 📌 Key Levels")
                st.write(f"**Nearest Resistance (1D):** {df.iloc[2]['Previous High']}")
                st.write(f"**Strong Support:** {df.iloc[2]['Body Top']}")
            else:
                st.error("Data nahi aa raha. 30 seconds baad try karo.")
        except:
            st.error("Network issue. Internet check karo aur button dubara dabaao.")

st.caption("Made for you • Works on Mobile")
