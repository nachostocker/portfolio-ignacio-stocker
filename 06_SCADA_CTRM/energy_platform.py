#!/usr/bin/env python
# coding: utf-8

# # =======================================================================
# # CTRM Trading + SCADA Control Platform
# # =======================================================================

# This is a UI in Streamlit where:
# 
# - Trading decisions generate dispatch signals
# - SCADA executes and controls assets
# - Battery optimizes based on price signals
# 
# This simulates an integrated energy trading and asset control environment.

# ## ------------------------------------------------------------
# ## Final Concept
# ## ------------------------------------------------------------

# In[1]:


#        ┌────────────────────┐
#        │   CTRM (Trading)   │
#        │ deals / prices     │
#        └─────────┬──────────┘
#                  ↓
#        ┌────────────────────┐
#        │ Dispatch Engine    │
#        │ (decision layer)   │
#        └─────────┬──────────┘
#                  ↓
#        ┌────────────────────┐
#        │ SCADA Control Room │
#        │ (AGC + battery)    │
#        └────────────────────┘


# ## ------------------------------------------------------------
# ## Complete App - Energy Platform
# ## ------------------------------------------------------------

# In[ ]:


import streamlit as st
import pandas as pd
import random
import time

st.set_page_config(layout="wide")

# =========================
# SESSION STATE
# =========================
if "deals" not in st.session_state:
    st.session_state.deals = []

if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame()

if "output" not in st.session_state:
    st.session_state.output = 50

if "soc" not in st.session_state:
    st.session_state.soc = 50

# =========================
# LOGIC
# =========================
def agc_step(setpoint, output):
    error = setpoint - output
    output += 0.25 * error
    freq = 50 + error * 0.01
    return output, error, freq

def battery_logic(price, soc):
    if price < 70:
        soc += 1
        action = "CHARGE"
    elif price > 120:
        soc -= 1
        action = "DISCHARGE"
    else:
        action = "IDLE"
    return max(0, min(100, soc)), action

def dispatch_from_trading():
    if st.session_state.deals:
        return st.session_state.deals[-1]["volume"]
    return random.uniform(40, 60)

# =========================
# TABS
# =========================
tab1, tab2, tab3 = st.tabs(["📈 Trading (CTRM)", "⚡ Control Room (SCADA)", "🔗 Integrated View"])

# =========================
# TAB 1 — CTRM
# =========================
with tab1:

    st.header("📈 Trading Desk")

    col1, col2 = st.columns(2)

    with col1:
        product = st.selectbox("Product", ["Gasoil", "Diesel", "Gasoline"])
        volume = st.slider("Volume (MW equivalent)", 30, 70, 50)
        price = st.slider("Price", 50, 150, 100)

        if st.button("Add Deal"):
            st.session_state.deals.append({
                "product": product,
                "volume": volume,
                "price": price
            })

    with col2:
        st.subheader("Deal Blotter")
        st.dataframe(pd.DataFrame(st.session_state.deals))

# =========================
# TAB 2 — SCADA
# =========================
with tab2:

    st.header("⚡ SCADA Control Room")

    run = st.checkbox("Run SCADA", value=True)

    placeholder = st.empty()

    while run:

        setpoint = dispatch_from_trading()

        output, error, freq = agc_step(setpoint, st.session_state.output)
        st.session_state.output = output

        market_price = st.session_state.deals[-1]["price"] if st.session_state.deals else 100

        soc, action = battery_logic(market_price, st.session_state.soc)
        st.session_state.soc = soc

        alarm = "OK"
        if abs(error) > 5:
            alarm = "IMBALANCE"
        if freq < 49.8 or freq > 50.2:
            alarm = "FREQ ALERT"

        new_row = {
            "setpoint": setpoint,
            "output": output,
            "frequency": freq,
            "error": error,
            "price": market_price,
            "soc": soc,
            "alarm": alarm
        }

        st.session_state.df = pd.concat(
            [st.session_state.df, pd.DataFrame([new_row])],
            ignore_index=True
        )

        df = st.session_state.df.tail(100)

        with placeholder.container():

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Output", f"{output:.2f}")
            c2.metric("Setpoint", f"{setpoint:.2f}")
            c3.metric("Frequency", f"{freq:.2f}")
            c4.metric("SOC", f"{soc}%")

            col1, col2 = st.columns(2)

            with col1:
                st.line_chart(df[["setpoint", "output"]])

            with col2:
                st.line_chart(df["frequency"])

            st.line_chart(df["soc"])

            if alarm != "OK":
                st.error(f"⚠️ {alarm}")
            else:
                st.success("System Stable")

        time.sleep(1)

# =========================
# TAB 3 — INTEGRATED VIEW
# =========================
with tab3:

    st.header("🔗 Trading ↔ SCADA Integration")

    st.markdown("""
### Concept:
- Trading decisions generate dispatch signals
- SCADA executes and controls assets
- Battery optimizes based on price signals

This simulates an integrated energy trading and asset control environment.
""")

    if not st.session_state.df.empty:
        st.line_chart(st.session_state.df[["setpoint", "output"]])

