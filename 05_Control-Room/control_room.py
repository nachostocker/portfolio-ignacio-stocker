#!/usr/bin/env python
# coding: utf-8

# # =======================================================================
# # SCADA - Asset Control
# # =======================================================================

# This is a UI in Streamlit that integrates:
# 
# - AGC simulator (real-time control)
# - Battery (dispatch based in price)
# - TSO metrics
# - Alarms
# - Control panel

# ## ------------------------------------------------------------
# ## UI Concept
# ## ------------------------------------------------------------

# In[3]:


#  ┌─────────────────────────────────────┐
#  │ ⚡ CONTROL ROOM                     │
#  ├──────────────┬──────────────────────┤
#  │ Control      │ Live Monitoring      │
#  │ Panel        │ (charts + KPIs)      │
#  ├──────────────┼──────────────────────┤
#  │ Battery      │ Alarms               │
#  └──────────────┴──────────────────────┘


# ## ------------------------------------------------------------
# ## Complete App - Control Room
# ## ------------------------------------------------------------

# In[1]:


## ------------------------------------------------------------
## Importing Libraries
## ------------------------------------------------------------

import streamlit as st
import random
import pandas as pd
import time

st.set_page_config(layout="wide")

## ------------------------------------------------------------
## Session State
## ------------------------------------------------------------

if "data" not in st.session_state:
    st.session_state.data = []

if "soc" not in st.session_state:
    st.session_state.soc = 50

if "output" not in st.session_state:
    st.session_state.output = 50

## ------------------------------------------------------------
## Control Logic
## ------------------------------------------------------------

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

    soc = max(0, min(100, soc))
    return soc, action

## ------------------------------------------------------------
## UI Header
## ------------------------------------------------------------

st.title("⚡ Energy Control Room")
st.caption("AGC + Battery Dispatch + Grid Monitoring")

## ------------------------------------------------------------
## Control Panel
## ------------------------------------------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🎛️ Dispatch Control")
    manual_setpoint = st.slider("Setpoint (MW)", 30, 70, 50)

with col2:
    st.subheader("💰 Market")
    price = st.slider("Market Price", 50, 150, 100)

with col3:
    st.subheader("▶️ Simulation")
    run = st.button("Run Step")

## ------------------------------------------------------------
## Run Simulation
## ------------------------------------------------------------

if run:

    output, error, freq = agc_step(manual_setpoint, st.session_state.output)
    st.session_state.output = output

    soc, action = battery_logic(price, st.session_state.soc)
    st.session_state.soc = soc

    alarm = "OK"
    if abs(error) > 5:
        alarm = "IMBALANCE"
    if freq < 49.8 or freq > 50.2:
        alarm = "FREQ ALERT"

    st.session_state.data.append({
        "setpoint": manual_setpoint,
        "output": output,
        "error": error,
        "frequency": freq,
        "price": price,
        "soc": soc,
        "alarm": alarm
    })

## ------------------------------------------------------------
## Data Frame
## ------------------------------------------------------------

df = pd.DataFrame(st.session_state.data)

## ------------------------------------------------------------
## KPI Row
## ------------------------------------------------------------

st.subheader("📊 Live KPIs")

k1, k2, k3, k4 = st.columns(4)

if not df.empty:
    k1.metric("Output (MW)", f"{df.iloc[-1]['output']:.2f}")
    k2.metric("Error", f"{df.iloc[-1]['error']:.2f}")
    k3.metric("Frequency", f"{df.iloc[-1]['frequency']:.2f} Hz")
    k4.metric("Battery SOC", f"{df.iloc[-1]['soc']}%")

## ------------------------------------------------------------
## Charts
## ------------------------------------------------------------

st.subheader("📈 Monitoring")

c1, c2 = st.columns(2)

with c1:
    if not df.empty:
        st.line_chart(df[["setpoint", "output"]])

with c2:
    if not df.empty:
        st.line_chart(df["frequency"])

## ------------------------------------------------------------
## Battery + Price
## ------------------------------------------------------------

st.subheader("🔋 Battery & Market")

c3, c4 = st.columns(2)

with c3:
    if not df.empty:
        st.line_chart(df["soc"])

with c4:
    if not df.empty:
        st.line_chart(df["price"])

## ------------------------------------------------------------
## Alarms
## ------------------------------------------------------------

st.subheader("🚨 Alarms")

if not df.empty:
    alarms = df[df["alarm"] != "OK"]

    if alarms.empty:
        st.success("No active alarms")
    else:
        st.error("Active Alerts")
        st.dataframe(alarms.tail(5))

