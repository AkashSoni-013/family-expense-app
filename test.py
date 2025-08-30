# test_conn.py
import mysql.connector
from mysql.connector import errorcode

config = {
    "user": "root",       # or "root"
    "password": "Akash@2003",
    "host": "127.0.0.1",
    "port": 3306,
    "database": "family_expenses",
}

try:
    cn = mysql.connector.connect(**config)
    print("Connected to database:", cn.database)
    cn.close()
except mysql.connector.Error as err:
    if err.errno == errorcode.ER_BAD_DB_ERROR:
        print("Database does NOT exist.")
    elif err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
        print("Access denied — check username/password/host.")
    else:
        print("Connection error:", err)
