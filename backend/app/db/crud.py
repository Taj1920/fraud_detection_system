import sqlite3
from backend.app.db.db import get_connection


def insert_prediction(data: dict):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO predictions (category,amt,gender,state,city_pop,age,hour,day,
    distance,trans_num, prediction, fraud_probability)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        data.get("category"),
        data.get("amt"),
        data.get("gender"),
        data.get("state"),
        data.get("city_pop"),
        data.get("age"),
        data.get("hour"),
        data.get("day"),
        data.get("distance"),
        data.get("trans_num"),
        data.get("prediction"),
        data.get("fraud_probability")
    )

    cursor.execute(query, values)
    conn.commit()

    cursor.close()
    conn.close()


def get_recent_transactions(n_samples):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT * FROM predictions ORDER BY id DESC LIMIT %s"
        cursor.execute(query,(n_samples,))
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()


def get_all_transactions():
    conn=get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT * FROM predictions"
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def get_transaction(trans_num):
    conn = get_connection()
    cursor=conn.cursor(dictionary=True)
    try:
        query = "SELECT * FROM predictions where trans_num = %s"
        cursor.execute(query,(trans_num,))
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def current_transactions(days):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS total_transactions,
                       SUM(amt) AS total_amount,
                       SUM(CASE WHEN prediction LIKE 'Fraud%' THEN 1 ELSE 0 END)
                          AS fraud_transactions
                FROM predictions
                WHERE created_at>= NOW() - INTERVAL %s DAY
        """
        cursor.execute(query,(days,))
        result = cursor.fetchone()
        return result
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def prev_transactions(days):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS total_transactions,
                       SUM(amt) AS total_amount,
                       SUM(CASE WHEN prediction LIKE 'Fraud%' THEN 1 ELSE 0 END)
                          AS fraud_transactions
                FROM predictions
                WHERE created_at BETWEEN
                      NOW() - INTERVAL %s DAY
                      AND
                      NOW() - INTERVAL %s DAY
        """
        cursor.execute(query,(days*2,days))
        result = cursor.fetchone()
        return result
    finally:
        cursor.close()
        conn.close()

def get_fraud_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT * FROM predictions WHERE prediction LIKE 'Fraud%'
                """
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def get_non_fraud_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT * FROM predictions WHERE prediction='Not Fraud'
                """
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def get_alert_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT * FROM predictions 
                WHERE prediction LIKE 'Fraud%'
                      AND
                      fraud_probability>=0.7

                """
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def get_high_alert_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT * FROM predictions 
            WHERE prediction LIKE 'Fraud%'
                AND
                fraud_probability>=0.9
                """
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def get_medium_alert_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT * FROM predictions 
            WHERE prediction LIKE 'Fraud%'
                AND
                fraud_probability BETWEEN 0.7 AND 0.89
                """
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()