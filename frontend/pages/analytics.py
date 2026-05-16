import pandas as pd
import streamlit as st
from api.client import state_wise


def show_state_wise_analytics():
    data = state_wise()
    df = pd.DataFrame({"state":data.keys(),
                       "count":data.values()})
    st.area_chart(data=df,x="state",y="count")


