#!/usr/bin/env python
# coding: utf-8

# # =======================================================================
# # Multi Asset SCADA Control Platform
# # =======================================================================

# This is a Streamlit user interface in which:
# 
# - TSO send signals (dispatch + frequency)
# - SCADA receives and controls multiple assets
# - Assets respond automatically (solar + battery + thermal)
# - System monitors and generates alarms.
#     
# This simulates an integrated environment for energy trading and the control of multiple assets.

# ## ------------------------------------------------------------
# ## Final Concept
# ## ------------------------------------------------------------

# In[1]:


#        ┌──────────────┐
#        │   TSO        │
#        │ dispatch/freq│
#        └──────┬───────┘
#               ↓
#        ┌──────────────┐
#        │ SCADA Core   │
#        │ control loop │
#        └──────┬───────┘
#               ↓
#   ┌────────────┬────────────┬────────────┐
#   │ Solar      │ Battery    │ Thermal    │
#   └────────────┴────────────┴────────────┘


# ## ------------------------------------------------------------
# ## Complete App - Multi-Asset Energy Platform
# ## ------------------------------------------------------------

# In[ ]:


# =========================
# IMPORT LIBRARIES
# =========================
import streamlit as st
import pandas as pd
import random
import time

st.set_page_config(layout="wide")

# =========================
# SESSION STATE
# =========================
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame()

if "battery_soc" not in st.session_state:
    st.session_state.battery_soc = 50

if "thermal_output" not in st.session_state:
    st.session_state.thermal_output = 30


# =========================
# TSO SIMULATOR
# =========================
def tso_signal():
    dispatch = random.uniform(80, 120)
    frequency = 50 + random.uniform(-0.2, 0.2)
    return dispatch, frequency


# =========================
# ASSETS
# =========================
def solar_generation():
    return random.uniform(20, 40)

def battery_control(dispatch_gap, soc):
    action = "IDLE"
    power = 0

    if dispatch_gap > 0 and soc > 10:
        power = min(dispatch_gap, 20)
        soc -= power * 0.1
        action = "DISCHARGE"

    elif dispatch_gap < 0 and soc < 90:
        power = min(abs(dispatch_gap), 20)
        soc += power * 0.1
        action = "CHARGE"

    return soc, power, action

def thermal_control(dispatch_gap, current_output):
    adjustment = 0.3 * dispatch_gap
    current_output += adjustment
    return max(0, current_output)


# =========================
# UI
# =========================
st.title("🌐 TSO → SCADA Multi-Asset Control Room")

run = st.sidebar.checkbox("▶️ Run Simulation", value=True)

placeholder = st.empty()

# =========================
# LOOP
# =========================
while run:

    dispatch, freq = tso_signal()

    solar = solar_generation()

    total_output = solar + st.session_state.thermal_output

    gap = dispatch - total_output

    # battery
    soc, batt_power, action = battery_control(gap, st.session_state.battery_soc)
    st.session_state.battery_soc = soc

    total_output += batt_power

    # thermal
    gap = dispatch - total_output
    thermal = thermal_control(gap, st.session_state.thermal_output)
    st.session_state.thermal_output = thermal

    total_output = solar + batt_power + thermal

    error = dispatch - total_output

    # alarms
    alarm = "OK"
    if abs(error) > 10:
        alarm = "CRITICAL IMBALANCE"
    elif freq < 49.8 or freq > 50.2:
        alarm = "FREQ ALERT"

    new_row = {
        "dispatch": dispatch,
        "total_output": total_output,
        "solar": solar,
        "battery": batt_power,
        "thermal": thermal,
        "soc": soc,
        "frequency": freq,
        "error": error,
        "alarm": alarm
    }

    st.session_state.df = pd.concat(
        [st.session_state.df, pd.DataFrame([new_row])],
        ignore_index=True
    )

    df = st.session_state.df.tail(100)

    with placeholder.container():

        st.subheader("📊 System Overview")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Dispatch (TSO)", f"{dispatch:.2f}")
        c2.metric("Total Output", f"{total_output:.2f}")
        c3.metric("Frequency", f"{freq:.2f}")
        c4.metric("Battery SOC", f"{soc:.1f}%")

        st.subheader("⚡ Asset Breakdown")

        col1, col2, col3 = st.columns(3)
        col1.metric("Solar", f"{solar:.2f}")
        col2.metric("Battery", f"{batt_power:.2f}")
        col3.metric("Thermal", f"{thermal:.2f}")

        st.subheader("📈 Dispatch vs Output")
        st.line_chart(df[["dispatch", "total_output"]])

        st.subheader("📉 Frequency")
        st.line_chart(df["frequency"])

        st.subheader("🔋 Battery SOC")
        st.line_chart(df["soc"])

        st.subheader("🚨 Alarms")
        if alarm == "OK":
            st.success("System Stable")
        else:
            st.error(alarm)

    time.sleep(1)

