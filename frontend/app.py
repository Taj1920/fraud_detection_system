import streamlit as st
from pathlib import Path
from streamlit_option_menu import option_menu
from pages.overview import show_overview
from pages.realtime import show_realtime_transactions
from pages.analytics import show_state_wise_analytics
from streamlit_autorefresh import st_autorefresh


#paths
ROOT_DIR = Path(__file__).resolve().parents[1]
logo_path = ROOT_DIR / "frontend" / "assets" / "logo.png"


st.set_page_config(page_title="Fraud Detection System",page_icon=logo_path,layout="wide")

# Auto refresh every 3 sec
# st_autorefresh(interval=5000, key="datarefresh")


with st.sidebar:
    st.subheader("Fraud Detection")
    st.logo(logo_path,size="large")
    selected = option_menu(
        menu_title=None,  
        options=["Overview", "Real-time Transactions", "Analytics","Transaction Search","Alerts"], 
        icons=["house", "activity", "bar-chart","search","bell"],
        default_index=0,
        styles={
            "container": {
                "background-color": "transparent", # Removes the dark background
                "padding": "0!important",          # Removes extra padding around the menu
            },
            "icon": {
                "font-size": "14px", # Reduced icon size (default is usually larger)
            }, 
            "nav-link": {
                "font-size": "14px", # Reduced text size
                "font-family":"Arial",
                "padding": "10px",   #  Reduced padding to make the boxes less tall
                "margin": "0px",
                "white-space": "nowrap",         #  Prevents the text from dropping down
                "overflow": "hidden",            #  Hides overflow if sidebar is too narrow
                "text-overflow": "ellipsis",
            }
        } 
    )



if selected=="Overview":
    show_overview()

elif selected=="Real-time Transactions":
    show_realtime_transactions()

elif selected=="Analytics":
    show_state_wise_analytics()

    



