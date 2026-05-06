import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(page_title="Binance Candle Levels", layout="wide")

st.title("📊 Binance Previous Candle Levels")
st.markdown("**Direct Binance API**")

coin = st.selectbox("Coin Choose Karo", 
    ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT"], index=0)

timeframes = {"1H": "1h", "4H": "4h", "1D": "1d", "3D": "3d", "1W": "1w"}

def get_data(symbol, interval):
    try:
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=2"
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            st.error(f"API Error: {resp.status_code}")
            return None
        data = resp.json()
        if not data or len(data) < 2:
            return None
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
    except Exception as e:
        return None

if st.button("🔄 Fetch Latest Data", use_container_width=True, type="primary"):
    with st.spinner("Binance se data la raha hoon..."):
        try:
            # Current Price
            price_url = f"https://api.binance.com/api/v3/ticker/price?symbol={coin}"
            current_price = float(requests.get(price_url, timeout=10).json()["price"])

            rows = []
            for name, iv in timeframes.items():
                row = get_data(coin, iv)
                if row:
                    rows.append(row)
                else:
                    st.warning(f"{name} ka data nahi mila")
                time.sleep(0.3)  # Rate limit avoid

            if rows:
                df = pd.DataFrame(rows)
                st.success(f"✅ **{coin}** | Current Price: **${current_price:,.2f}**")
                st.dataframe(df, use_container_width=True, hide_index=True)

                st.markdown("### 📌 Key Levels")
                st.write(f"**Nearest Resistance (1D High):** {df.iloc[2]['Previous High']}")
                st.write(f"**Strong Support (Daily Body Top):** {df.iloc[2]['Body Top']}")
            else:
                st.error("Koi bhi data nahi mila. Thodi der baad try karo.")
        except Exception as e:
            st.error("Binance API se connect nahi ho pa raha. Internet fast karo ya 1-2 minute baad try karo.")

st.caption("Made for you • Mobile Friendly")
