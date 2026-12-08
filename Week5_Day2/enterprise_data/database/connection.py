
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    """Connect to PostgreSQL using the read-only user."""

    connection = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    return connection


if __name__ == "__main__":
    try:
        conn = get_db_connection()
        print("PostgreSQL connection successful!")

        cursor = conn.cursor()
        cursor.execute("SELECT current_user, current_database();")

        result = cursor.fetchone()

        print("Database user:", result[0])
        print("Database name:", result[1])

        cursor.close()
        conn.close()

    except Exception as error:
        print("Database connection failed:", error)
