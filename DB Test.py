import pyodbc

def db_connect():
    try:
        conn = pyodbc.connect(
            r"Driver={SQL Server};"
            r"Server=DESKTOP-VNDJ85A\REPSERVER;"
            r"Database=subdb;"
            r"Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        print("Connected to SQL Server successfully.")

    except Exception as e:
        print("DB Connection Error:", e)

db_connect()

import datetime

def log(self, user_text=None, return_type=None,
        intent=None, llm_time=None, response=None,
        remarks=None, status=None ,
        user=None, assistant_version=None
):

    timestamp = datetime.datetime.now()

    try:
        self.cursor.execute("""
            INSERT INTO 
            (timestamp, user_text, intent,  llm_time, response, return_type, remarks ,user , assistant_version ,status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (timestamp, user_text, intent, llm_time, response, return_type, remarks ,user , assistant_version , status))

        self.conn.commit()

    except Exception as e:
        print("DB Log Error:", e)



