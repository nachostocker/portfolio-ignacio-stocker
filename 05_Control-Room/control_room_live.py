#!/usr/bin/env python
# coding: utf-8

# # =======================================================================
# # SCADA - Asset Control Real-Time
# # =======================================================================

# This is a UI in Streamlit that integrates:
# 
# - Live data
# - AGC simulator (real-time control)
# - Battery (dispatch based in price)
# - Dynamic KPIs
# - Visual alarms
# - Real-time control panel

# ## ------------------------------------------------------------
# ## UI Concept
# ## ------------------------------------------------------------

# In[1]:


# ┌─────────────────────────────────────┐
# │ ⚡ CONTROL ROOM                     │
# ├──────────────┬──────────────────────┤
# │ Control      │ Live Monitoring      │
# │ Panel        │ (charts + KPIs)      │
# ├──────────────┼──────────────────────┤
# │ Battery      │ Alarms               │
# └──────────────┴──────────────────────┘


# ## ------------------------------------------------------------
# ## Complete App - Control Room Real-Time
# ## ------------------------------------------------------------

# In[ ]:


# =========================
# IMPORT LIBRARIES
# =========================

import streamlit as st
import pandas as pd
import random
import time

# =========================
# CONFIG
# =========================
st.set_page_config(layout="wide")

# Dark Style SCADA
st.markdown("""
<style>
body {
    background-color: #0e1117;
    color: #ffffff;
}
.metric-box {
    background-color: #1c1f26;
    padding: 10px;
    border-radius: 10px;
    text-align: center;
}
.alarm-ok {color: #00ff00;}
.alarm-warning {color: orange;}
.alarm-critical {color: red; font-weight: bold;}
</style>
""", unsafe_allow_html=True)

st.title("⚡ SCADA Control Room (Live Simulation)")
st.caption("Real-time AGC + Battery + Grid Monitoring")

# =========================
# SESSION STATE
# =========================
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(columns=[
        "time", "setpoint", "output", "error", "frequency", "price", "soc", "alarm"
    ])

if "output" not in st.session_state:
    st.session_state.output = 50

if "soc" not in st.session_state:
    st.session_state.soc = 50

# =========================
# SIDEBAR CONTROL
# =========================
st.sidebar.header("🎛️ Control Panel")

setpoint = st.sidebar.slider("Setpoint (MW)", 30, 70, 50)
price = st.sidebar.slider("Market Price", 50, 150, 100)

run = st.sidebar.checkbox("▶️ Run Simulation", value=True)
speed = st.sidebar.slider("Speed (sec)", 1, 5, 1)

# =========================
# LOGIC
# =========================
def agc_step(setpoint, output):
    error = setpoint - output
    output += 0.25 * error
    frequency = 50 + error * 0.01
    return output, error, frequency

def battery_logic(price, soc):
    action = "IDLE"
    if price < 70:
        soc += 1
        action = "CHARGE"
    elif price > 120:
        soc -= 1
        action = "DISCHARGE"
    return max(0, min(100, soc)), action

def get_alarm(error, freq):
    if abs(error) > 8:
        return "CRITICAL"
    elif abs(error) > 5:
        return "WARNING"
    elif freq < 49.8 or freq > 50.2:
        return "FREQ ALERT"
    else:
        return "OK"

# =========================
# PLACEHOLDERS (for live update)
# =========================
kpi_placeholder = st.empty()
chart_placeholder = st.empty()
alarm_placeholder = st.empty()

# =========================
# MAIN LOOP
# =========================
while run:

    # Step Simulation
    output, error, freq = agc_step(setpoint, st.session_state.output)
    st.session_state.output = output

    soc, action = battery_logic(price, st.session_state.soc)
    st.session_state.soc = soc

    alarm = get_alarm(error, freq)

    new_row = {
        "time": len(st.session_state.df),
        "setpoint": setpoint,
        "output": output,
        "error": error,
        "frequency": freq,
        "price": price,
        "soc": soc,
        "alarm": alarm
    }

    st.session_state.df = pd.concat(
        [st.session_state.df, pd.DataFrame([new_row])],
        ignore_index=True
    )

    df = st.session_state.df.tail(100)

    # =========================
    # KPIs
    # =========================
    with kpi_placeholder.container():
        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Output (MW)", f"{output:.2f}")
        c2.metric("Error", f"{error:.2f}")
        c3.metric("Frequency", f"{freq:.2f} Hz")
        c4.metric("Battery SOC", f"{soc}%")

    # =========================
    # CHARTS
    # =========================
    with chart_placeholder.container():
        col1, col2 = st.columns(2)

        with col1:
            st.line_chart(df[["setpoint", "output"]])

        with col2:
            st.line_chart(df["frequency"])

        col3, col4 = st.columns(2)

        with col3:
            st.line_chart(df["soc"])

        with col4:
            st.line_chart(df["price"])

    # =========================
    # ALARMS
    # =========================
    with alarm_placeholder.container():
        st.subheader("🚨 Alarm Status")

        if alarm == "OK":
            st.markdown('<p class="alarm-ok">SYSTEM NORMAL</p>', unsafe_allow_html=True)
        elif alarm == "WARNING":
            st.markdown('<p class="alarm-warning">IMBALANCE WARNING</p>', unsafe_allow_html=True)
        else:
            st.markdown('<p class="alarm-critical">CRITICAL ALERT</p>', unsafe_allow_html=True)

        recent = df[df["alarm"] != "OK"].tail(5)
        if not recent.empty:
            st.dataframe(recent)

    time.sleep(speed)

