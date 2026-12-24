import os
import psycopg2


def get_connection():
    connection = psycopg2.connect(
        dbname="laba4",
        user="postgres",
        password=os.getenv("DB_PASSWORD"),
        host="localhost",
        port="5432"
    )
    return connection

