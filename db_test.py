import os
import psycopg

try:
    conn = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    print("Successfully connected to PostgreSQL!")

    with conn.cursor() as cur:
        cur.execute("SELECT current_database(), current_user;")
        result = cur.fetchone()
        print("Database:", result[0])
        print("User:", result[1])

    conn.close()

except Exception as e:
    print("Database connection failed:", e)
