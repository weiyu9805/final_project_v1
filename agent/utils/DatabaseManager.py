import os
import psycopg2
from langchain_community.utilities import SQLDatabase
from dotenv import load_dotenv

load_dotenv()
POSTGRE_URL = os.getenv("POSTGRE_URL")
print(POSTGRE_URL)

class DatabaseManager:
    def get_connect(self):
        try:
            connect = psycopg2.connect(f"postgresql://{POSTGRE_URL}")
        except (psycopg2.DatabaseError, Exception) as error:
            print(f"發生錯誤: {error}")
        return connect
    
    def get_schema6(self):
        db = SQLDatabase.from_uri(f"postgresql+psycopg2://{POSTGRE_URL}")
        return db.get_table_info()
    
    def list_table(self):
        db = SQLDatabase.from_uri(f"postgresql+psycopg2://{POSTGRE_URL}")
        return db.get_table_names()

    def execute_query(self, query: str) -> str:
        """Execute SQL query on the local Postgres database and return results."""
        connect = self.get_connect()
        cursor = connect.cursor()
        cursor.execute(query)

        # 取得所有查詢結果，return tuple list。
        # 如果沒有查詢結果，則傳回空列表。
        results = cursor.fetchall()

        # 關閉cursor & 連接
        cursor.close()
        connect.close()

        return results

if __name__ == '__main__':
    print(DatabaseManager().list_table())
    print(DatabaseManager().get_schema6())
    print(DatabaseManager().execute_query("SELECT * FROM mobiles LIMIT 10;"))