import os
import pandas as pd
import streamlit as st
from api.client import analytics_summary
import plotly.express as px
from pages.analytics import category_wise_analytics,month_wise_analytics

def show_overview():
    #KPI metrics
    data = analytics_summary()
    m1,m2,m3,m4,m5 = st.columns(5)
    with m1.container(border=True,horizontal_alignment="center"):
        st.image(os.path.join("frontend","assets","credit-card.png"),width=25)
        st.metric("Total Transactions",value=data["total_transactions"],delta=10000,width="content")

    with m2.container(border=True,horizontal_alignment="center"):
        st.image(os.path.join("frontend","assets","shield-fraud.png"),width=25)
        st.metric("Fraud Transactions",value=data["fraud_transactions"],delta=500,delta_color="red",width="content" )

    with m3.container(border=True,horizontal_alignment="center"):
        st.image(os.path.join("frontend","assets","shield-notfraud.png"),width=25)
        st.metric("Non-Fraud Trans..",value=data["non_fraud_transactions"],delta=10000,width="content")

    with m4.container(border=True,horizontal_alignment="center"):
        st.image(os.path.join("frontend","assets","fraud-rate.png"),width=25)
        st.metric("Fraud rate",value=round(data["fraud_rate"],ndigits=2),delta=40,delta_color="red",width="content")

    with m5.container(border=True,horizontal_alignment="center"):
        st.image(os.path.join("frontend","assets","calendar.png"),width=25)
        st.metric("Today's Transactions",value=data["todays_transactions"],delta=10000,width="content")
        
    col1,col2 = st.columns(2)
    with col1:
        month_wise_analytics()
    with col2:
        category_wise_analytics()
