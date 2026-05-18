import requests
import streamlit as st

BASE_URL = 'http://localhost:8000'

#model prediction
def model_prediction():
    response = requests.get(f"{BASE_URL}/predict")
    if response.status_code==200:
        return response.json()
    return []


#transactions

#all transactions
def get_transactions():
    response = requests.get(f"{BASE_URL}/transactions")
    if response.status_code==200:
        return response.json()
    
    return []



#specific transaction
def get_transaction(trans_num):
    response = requests.get(f"{BASE_URL}/transactions/{trans_num}")
    if response.status_code==200:
        return response.json()
    return []

#sample transactions
def get_sam_transaction(n_samples=10):
    response = requests.get(f"{BASE_URL}/transactions/sample_transactions/{n_samples}")
    if response.status_code==200:
        return response.json()
    return []

#fraud
def get_fraud():
    response = requests.get(f"{BASE_URL}/transactions/fraud")
    if response.status_code==200:
        return response.json()
    return []

#not-fraud
def get_not_fraud():
    response = requests.get(f"{BASE_URL}/transactions/not_fraud")
    if response.status_code==200:
        return response.json()
    return []


#analytics
def analytics_summary():
    response = requests.get(f"{BASE_URL}/analytics/summary")
    if response.status_code==200:
        return response.json()
    return []

def state_wise():
    response = requests.get(f"{BASE_URL}/analytics/state-wise")
    if response.status_code==200:
        return response.json()
    return []

def month_wise():
    response = requests.get(f"{BASE_URL}/analytics/month-wise-trends")
    if response.status_code==200:
        return response.json()
    return []

def category_wise():
    response = requests.get(f"{BASE_URL}/analytics/category-wise-fraud")
    if response.status_code==200:
        return response.json()
    return []

#health
def system_health():
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code==200:
        return response.json()
    return []


#alerts

def get_alerts():
    response = requests.get(f"{BASE_URL}/alerts")
    if response.status_code==200:
        return response.json()
    return []

def get_high_alerts():
    response = requests.get(f"{BASE_URL}/alerts/high")
    if response.status_code==200:
        return response.json()
    return []

def get_med_alerts():
    response = requests.get(f"{BASE_URL}/alerts/medium")
    if response.status_code==200:
        return response.json()
    return []

def get_stats():
    response = requests.get(f"{BASE_URL}/alerts/stats")
    if response.status_code==200:
        return response.json()
    return []
