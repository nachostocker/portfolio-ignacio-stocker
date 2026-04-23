#!/usr/bin/env python
# coding: utf-8

# # =======================================================================
# # 05. Mini CTRM Automation Demo
# # =======================================================================

# ## =========================
# ## IMPORT LIBRARIES
# ## =========================

# In[1]:


import streamlit as st
import re
import pandas as pd
from dataclasses import dataclass, asdict
from jinja2 import Template


# ## =========================
# ## CONFIG
# ## =========================

# In[2]:


st.set_page_config(layout="wide")
st.title("⚡ Mini CTRM Automation Platform")
st.caption("Email → Deal Capture → Contract → Operations")


# ## =========================
# ## SESSION DB (fake CTRM)
# ## =========================

# In[3]:


if "deals" not in st.session_state:
    st.session_state.deals = []


# ## =========================
# ## DATA MODEL
# ## =========================

# In[4]:


@dataclass
class TradeData:
    id: int
    product: str
    volume: str
    price: str
    incoterm: str
    counterparty: str
    status: str = "NEW"


# ## =========================
# ## PARSER
# ## =========================

# In[5]:


def parse_email(text):

    product = re.search(r'(diesel|gasoil|gasoline|naphtha|jet fuel)', text, re.I)
    volume = re.search(r'(\d{1,3}(?:,\d{3})*|\d+)\s?(mt|bbl|tons)', text, re.I)
    price = re.search(r'\$\s?(\d+(\.\d+)?)', text)
    incoterm = re.search(r'\b(FOB|CIF|CFR|EXW)\b', text, re.I)
    counterparty = re.search(r'with\s([A-Z][A-Za-z0-9 &]+)', text)

    return {
        "product": product.group(1) if product else "",
        "volume": volume.group() if volume else "",
        "price": price.group(1) if price else "",
        "incoterm": incoterm.group(1) if incoterm else "",
        "counterparty": counterparty.group(1) if counterparty else "",
    }


# ## =========================
# ## CONTRACT ENGINE
# ## =========================

# In[6]:


contract_template = """
SALES AGREEMENT

Counterparty: {{ counterparty }}
Product: {{ product }}
Quantity: {{ volume }}
Price: {{ price }} USD
Incoterm: {{ incoterm }}

Status: {{ status }}
"""

def generate_contract(deal):
    return Template(contract_template).render(**deal)


# ## =========================
# ## OPS ENGINE
# ## =========================

# In[7]:


def generate_ops(deal):
    return f"""
OPERATIONAL INSTRUCTION

Product: {deal['product']}
Quantity: {deal['volume']}
Counterparty: {deal['counterparty']}
Incoterm: {deal['incoterm']}

→ Inspection to be scheduled
→ Terminal to be contacted
→ Documents to be prepared
"""


# ## =========================
# ## UI TABS
# ## =========================

# In[8]:


tab1, tab2, tab3 = st.tabs(["📩 New Deal", "📊 Deal Blotter", "🔎 Deal Details"])


# ## =========================
# ## TAB 1 - NEW DEAL
# ## =========================

# In[9]:


with tab1:

    st.subheader("📩 Email Input")

    email = st.text_area("Paste trade email")

    if st.button("⚙️ Extract & Create Deal"):

        parsed = parse_email(email)

        deal_id = len(st.session_state.deals) + 1

        new_deal = TradeData(
            id=deal_id,
            product=parsed["product"],
            volume=parsed["volume"],
            price=parsed["price"],
            incoterm=parsed["incoterm"],
            counterparty=parsed["counterparty"]
        )

        st.session_state.deals.append(asdict(new_deal))

        st.success(f"Deal #{deal_id} created")

        st.json(parsed)


# ## =========================
# ## TAB 2 - DEAL BLOTTER
# ## =========================

# In[10]:


with tab2:

    st.subheader("📊 Deal Blotter")

    if st.session_state.deals:
        df = pd.DataFrame(st.session_state.deals)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No deals yet")


# ## =========================
# ## TAB 3 - DEAL DETAILS
# ## =========================

# In[11]:


with tab3:

    st.subheader("🔎 Select Deal")

    if st.session_state.deals:

        deal_ids = [d["id"] for d in st.session_state.deals]

        selected_id = st.selectbox("Choose deal ID", deal_ids)

        deal = next(d for d in st.session_state.deals if d["id"] == selected_id)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📊 Deal Ticket")
            st.json(deal)

            new_status = st.selectbox(
                "Update Status",
                ["NEW", "CONFIRMED", "INVOICED", "CLOSED"],
                index=["NEW", "CONFIRMED", "INVOICED", "CLOSED"].index(deal["status"])
            )

            if st.button("Update Status"):
                deal["status"] = new_status
                st.success("Status updated")

        with col2:
            st.subheader("📄 Contract")
            st.code(generate_contract(deal))

            st.subheader("🧾 Ops Instructions")
            st.code(generate_ops(deal))

    else:
        st.info("No deals available")

