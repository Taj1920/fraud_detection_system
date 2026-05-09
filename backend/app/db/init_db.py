from backend.app.db.db import get_connection


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS predictions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        category VARCHAR(50),
        amt FLOAT,
        gender VARCHAR(3),
        state VARCHAR(10),
        city_pop INTEGER,
        age INTEGER,
        hour INTEGER,
        day INTEGER,
        distance FLOAT,
        trans_num VARCHAR(50),
        prediction VARCHAR(50),
        fraud_probability FLOAT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

    cursor.execute(query)
    conn.commit()


if __name__ == "__main__":
    create_table()