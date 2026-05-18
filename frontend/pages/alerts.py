import pandas as pd
import os
import streamlit as st
import plotly.express as px
from api.client import get_alerts,get_high_alerts,get_med_alerts,get_stats


def show_alerts():
    #alert metrics
    data = get_stats()
    m1,m2,m3 = st.columns(3)
    with m1.container(border=True,horizontal_alignment="center"):
        c1,c2 =st.columns(2,gap=None)
        c1.image(os.path.join("frontend","assets","total_alerts.png"),width=80)
        c2.metric("Total Alerts",value=data["total_alerts"],delta=1000,delta_color="red",width="content")
    with m2.container(border=True,horizontal_alignment="center"):
        c1,c2 =st.columns(2,gap=None)
        c1.image(os.path.join("frontend","assets","high-risk.png"),width=80)
        c2.metric("High risk Alerts",value=data["high_alerts"],delta=1000,delta_color="red",width="content")
    with m3.container(border=True,horizontal_alignment="center"):
        c1,c2 =st.columns(2,gap=None)
        c1.image(os.path.join("frontend","assets","med_risk.png"),width=100)
        c2.metric("Medium risk Alerts",value=data["med_alerts"],delta=500,delta_color="red",width="content")
    #fraud alerts
    data = get_alerts()
    df = pd.DataFrame(data)
    st.write("Fraud alerts")
    st.write(df)
    #high risk alerts
    data = get_high_alerts()
    df = pd.DataFrame(data)
    st.write("High risk Fraud")
    st.write(df)
    #medium risk alerts
    data = get_med_alerts()
    df = pd.DataFrame(data)
    st.write("Medium risk Fraud")
    st.write(df)

