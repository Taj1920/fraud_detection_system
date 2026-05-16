import pandas as pd
import streamlit as st
from api.client import get_sam_transaction


def show_realtime_transactions():
    data = get_sam_transaction(20)
    df = pd.DataFrame(data)
    st.write(df)


