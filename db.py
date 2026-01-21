import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="nutri",
    user="postgres",
    password="root" 
)

cursor = conn.cursor()