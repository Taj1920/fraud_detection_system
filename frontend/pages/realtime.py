import pandas as pd
import streamlit as st
from api.client import get_sam_transaction,get_fraud,get_not_fraud


def show_realtime_transactions():
    data = get_sam_transaction(20)
    st.write("Recent Transactions")
    df = pd.DataFrame(data)
    st.write(df)

def fraud_transactions():
    data = get_fraud()
    st.write("Fraud Transactions")
    df = pd.DataFrame(data)
    st.write(df)

def non_fraud_transactions():
    data = get_not_fraud()
    st.write("Not Fraud Transactions")
    df = pd.DataFrame(data)
    st.write(df)

