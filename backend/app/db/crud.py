from backend.app.db.db import get_connection
from fraud_detection.utils.logger import get_logger


#logger
logger = get_logger(__name__)

def insert_prediction(data: dict):
    conn = get_connection()
    cursor = conn.cursor()

    prediction = data.get("prediction")
    if str(prediction).strip() in {"1", "Fraud"}:
        prediction = "Fraud"
    elif str(prediction).strip() in {"0", "Not Fraud"}:
        prediction = "Not Fraud"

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
        prediction,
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
    cursor = conn.cursor(dictionary=True)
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
                       SUM(CASE WHEN prediction = '1' OR prediction LIKE 'Fraud%' THEN 1 ELSE 0 END)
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
                       SUM(CASE WHEN prediction = '1' OR prediction LIKE 'Fraud%' THEN 1 ELSE 0 END)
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
                SELECT * FROM predictions
                WHERE prediction = '1' OR prediction LIKE 'Fraud%'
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
                SELECT * FROM predictions
                WHERE prediction = '0' OR prediction='Not Fraud'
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
                WHERE (prediction = '1' OR prediction LIKE 'Fraud%')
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
            WHERE (prediction = '1' OR prediction LIKE 'Fraud%')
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
            WHERE (prediction = '1' OR prediction LIKE 'Fraud%')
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

def todays_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS todays_transactions,
                SUM(amt) AS total_amt_today
                FROM predictions
                WHERE DATE(created_at)=CURDATE()
                """
        cursor.execute(query)
        return cursor.fetchone()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def yesterdays_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS yesterdays_transactions,
                SUM(amt) AS total_amt_yesterday
                FROM predictions
                WHERE DATE(created_at)=CURDATE() - INTERVAL 1 DAY
                """
        cursor.execute(query)
        return cursor.fetchone()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def todays_fraud_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS todays_fraud
                FROM predictions
                WHERE (prediction = '1' OR prediction LIKE 'Fraud%')
                  AND DATE(created_at)=CURDATE()
                """
        cursor.execute(query)
        return cursor.fetchone()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def yesterdays_fraud_transactions():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS yesterdays_fraud
                FROM predictions
                WHERE (prediction = '1' OR prediction LIKE 'Fraud%')
                  AND DATE(created_at)=CURDATE() - INTERVAL 1 DAY
                """
        cursor.execute(query)
        return cursor.fetchone()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def todays_high_risk():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS todays_high_risk
                FROM predictions
                WHERE fraud_probability>=0.9 AND DATE(created_at)=CURDATE()
                """
        cursor.execute(query)
        return cursor.fetchone()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def yesterdays_high_risk():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
                SELECT COUNT(*) AS yesterdays_high_risk
                FROM predictions
                WHERE fraud_probability>=0.9 AND DATE(created_at)=CURDATE() - INTERVAL 1 DAY
                """
        cursor.execute(query)
        return cursor.fetchone()
    except Exception as e:
        return None
    finally:
        cursor.close()
        conn.close()

def get_transactions_for_drift(n_samples:int):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT
                category, amt, gender, state, city_pop,
                age, hour, day, distance
            FROM predictions
            ORDER BY id DESC
            LIMIT %s
        """
        cursor.execute(query,(n_samples,))
        return cursor.fetchall()
    except Exception as e:
        logger.exception("Failed to fetch transactions for drift detection: %s", e)
        return None
    finally:
        if conn is not None:
            conn.close()