import os
import pandas as pd
import streamlit as st
from api.client import *
import plotly.express as px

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

    #Fraud by category donut chart
    category = category_wise()
    df = pd.DataFrame({"category":category.keys(),
                       "count":category.values()})
    fig = px.pie(df,
                 values="count",
                 names="category",hole=0.5,title="Fraud by Category")
    st.plotly_chart(fig)
