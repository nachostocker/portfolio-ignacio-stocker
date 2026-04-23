#!/usr/bin/env python
# coding: utf-8

# # =======================================================================
# # 04. Trading Operations Automation Demo
# # =======================================================================

# ## =========================
# ## IMPORT LIBRARIES
# ## =========================

# In[1]:


import streamlit as st
import re
from dataclasses import dataclass
from jinja2 import Template


# ## =========================
# ## CONFIG UI
# ## =========================

# In[2]:


st.set_page_config(page_title="Ops Automation Demo", layout="wide")

st.title("⚙️ Trading Ops Automation Demo")
st.caption("Email → Structured Trade → Contract → Ops Instructions")


# ## =========================
# ## DATA MODEL
# ## =========================

# In[3]:


@dataclass
class TradeData:
    product: str = None
    volume: str = None
    price: str = None
    incoterm: str = None
    counterparty: str = None


# # =========================
# # EMAIL PARSER
# # =========================

# In[4]:


def parse_trade_email(text: str) -> TradeData:

    product = re.search(r'(diesel|gasoil|gasoline|naphtha|jet fuel)', text, re.I)
    volume = re.search(r'(\d{1,3}(?:,\d{3})*|\d+)\s?(mt|bbl|tons)', text, re.I)
    price = re.search(r'\$\s?(\d+(\.\d+)?)', text)
    incoterm = re.search(r'\b(FOB|CIF|CFR|EXW)\b', text, re.I)
    counterparty = re.search(r'with\s([A-Z][A-Za-z0-9 &]+)', text)

    return TradeData(
        product=product.group(1) if product else "N/A",
        volume=volume.group() if volume else "N/A",
        price=price.group(1) if price else "N/A",
        incoterm=incoterm.group(1) if incoterm else "N/A",
        counterparty=counterparty.group(1) if counterparty else "N/A",
    )


# # =========================
# # CONTRACT TEMPLATE
# # =========================

# In[5]:


contract_template = """
SALES AGREEMENT

Counterparty: {{ counterparty }}
Product: {{ product }}
Quantity: {{ volume }}
Price: {{ price }} USD
Incoterm: {{ incoterm }}

This agreement is subject to standard industry terms.
"""


def generate_contract(trade: TradeData):
    template = Template(contract_template)
    return template.render(trade.__dict__)


# ## =========================
# ## OPS INSTRUCTIONS
# ## =========================

# In[6]:


def generate_ops(trade: TradeData):

    return f"""
OPERATIONAL INSTRUCTION

Please arrange inspection for the following cargo:

• Product: {trade.product}
• Quantity: {trade.volume}
• Counterparty: {trade.counterparty}
• Incoterm: {trade.incoterm}

Kindly confirm scheduling with all stakeholders.
"""


# ## =========================
# ## DEMO EMAIL
# ## =========================

# In[7]:


demo_email = """
Deal confirmation:

We confirm a deal with ABC Energy for 5,000 MT gasoil at $82.5 CIF Rotterdam.
"""


# ## =========================
# ## UI LAYOUT
# ## =========================

# In[8]:


col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📩 Input Email")

    email_input = st.text_area(
        "Paste trade email here:",
        value="",
        height=200
    )

    if st.button("🧪 Load Demo Email"):
        email_input = demo_email
        st.session_state["email"] = demo_email

    parse_button = st.button("⚙️ Parse Email")


# ## =========================
# ## PROCESSING
# ## =========================

# In[9]:


if parse_button and email_input:

    trade = parse_trade_email(email_input)

    contract = generate_contract(trade)
    ops = generate_ops(trade)

    with col2:
        st.subheader("📊 Extracted Trade Data")

        st.json(trade.__dict__)

        st.subheader("📄 Generated Contract")
        st.code(contract, language="text")

        st.subheader("🧾 Ops Instructions")
        st.code(ops, language="text")


# ## =========================
# ## FOOTER INSIGHT
# ## =========================

# In[10]:


st.markdown("---")
st.markdown("💡 **Concept:** This demo transforms unstructured trade emails into structured deal + operational outputs (CTRMs-ready workflow).")

