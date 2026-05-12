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


def get_samples(n_samples):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT * FROM predictions ORDER BY id DESC LIMIT %s"
        cursor.execute(query,(n_samples,))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_transactions():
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

def current_transactions_count():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT COUNT(*) AS todays_transactions FROM predictions WHERE DATE(created_at)=CURDATE()"
        cursor.execute(query)
        result = cursor.fetchone()
        return result["todays_transactions"] if result else 0
    finally:
        cursor.close()
        conn.close()