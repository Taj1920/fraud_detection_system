import pandas as pd
import streamlit as st
import plotly.express as px
from api.client import state_wise,category_wise,month_wise


def show_state_wise_analytics():
    data = state_wise()
    st.write("Fraud by State")
    df = pd.DataFrame({"state":data.keys(),
                       "count":data.values()})
    st.area_chart(data=df,x="state",y="count")


def category_wise_analytics():
    #Fraud by category donut chart
    category = category_wise()
    df = pd.DataFrame({"category":category.keys(),
                    "count":category.values()})
    st.write("Fraud by category")
    fig = px.pie(df,
                values="count",
                names="category",hole=0.5,title="Fraud by Category")
    st.plotly_chart(fig,use_container_width=True)

def month_wise_analytics():
    data = month_wise()
    df = pd.DataFrame({"Month":data.keys(),
                       "count":data.values()})
    st.write("Fraud by month")
    st.bar_chart(df,x="Month",y="count")

def show_analytics():
    col1,col2 = st.columns(2)
    with col1:
        show_state_wise_analytics()
    with col2:
        category_wise_analytics()

    month_wise_analytics()