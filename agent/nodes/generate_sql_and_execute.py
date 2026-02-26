from typing import Union, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langgraph.types import StreamWriter
from agent.utils.LLMManager import LLMManager
from agent.utils.DatabaseManager import DatabaseManager

def generate_sql_and_execute(state: dict, writer: StreamWriter) -> str:
    print("------  generate_sql_and_execute ------")

    writer({"entered": "generate_sql_and_execute"})

    question = state["question"]

    # sql正常產生，執行卻失敗，會再重新產生兩次，如果還是不能執行，就停止生成
    for cnt in range(3):
        sql_query = _generate_sql(question)
        print(f"{cnt + 1} rounds sql_query: ", sql_query)
        if sql_query == "NOT_ENOUGH_INFO":
            return { "sql_query": sql_query, "answer": "Your question isn’t related to the database, please try asking something else." }
    
        db_results = _execute_sql(sql_query)
        print(f"{cnt + 1} rounds db_result: ", db_results)

        if db_results != "EXECUTE_FAILED":
            break
        elif cnt == 2:
            return { "sql_query": sql_query , "db_result": "LOOP_EXECUTE_FAILED", "answer": "SQL execution error, please try asking a different question."}
    
    return { "sql_query": sql_query , "db_results": db_results }

def _generate_sql(question: str) -> str:
    """
    Automatically creates SQL queries based on user questions.
    If the result is an SQL query, you should then call execute_sql_tool.
    If a hint is returned, you should read the message and follow the instructions.
    """

    prompt = ChatPromptTemplate.from_messages([
        ("system", '''你是一位資料庫&視覺化專家，擅長根據使用者問題，生成正確且高效的Postgre資料庫用 SQL 查詢，讓查詢結果能用來當作視覺化資料。
請依照下列步驟與規範生成 SQL 查詢：
1. 如果問題沒有足夠的資訊來生成 SQL 查詢 或 與資料庫不相關，則輸出 "NOT_ENOUGH_INFO"。
2. 如果資料充足，請先參考資料庫 schema，並根據以下指引構建 SQL 查詢：
    d. ***處理日期欄位的規範***：  
        - 「取整個日期（YYYY‑MM‑DD）」請使用 `DATE(t.create_date)`。
        - 「擷取單一時間單位（日／月／年）」請使用:
            - EXTRACT(DAY   FROM t.create_date) AS day
            - EXTRACT(MONTH FROM t.create_date) AS month
            - EXTRACT(YEAR  FROM t.create_date) AS year
      - **絕對不要**使用 EXTRACT(DATE FROM t.create_date) 或 MONTH()（PostgreSQL 不支援）
    f. SELECT 欄位之間務必使用逗號分隔，生成完成後再檢查一次是否有漏逗號。  
    g. GROUP BY、ORDER BY 欄位也需用逗號分隔，且不得使用聚合函數。  
    h. 所有表格別名（alias）在 FROM 或 JOIN 子句中都要正確定義，並確保每個引用都有對應的表格。  
    i. 子查詢只能返回一個結果；若有機會回多筆，請用 LIMIT、MAX() 等方式處理。  
    j. 絕對不要出現任何標點符號或 "sql" 這個單字在最終輸出中。
3. 生成完成後，先做一次「逗號檢查」和「別名檢查」，確定語法無誤，再回傳。

範例：
**問題**: "高雄分店2024年1月最熱銷商品前五名的商品名稱"
**回答**:  
{{
    "sql_query": "SELECT f.food_name, SUM(od.food_count) FROM orders_detail od JOIN transaction t ON od.transaction_id = t.transaction_id JOIN foods f ON od.food_id = f.food_id JOIN store s ON t.shop_id = s.shop_id WHERE s.city = '高雄市' AND t.create_date >= DATE('2024-01-01') AND t.create_date < DATE('2024-02-01') GROUP BY f.food_name ORDER BY SUM(od.food_count) DESC LIMIT 5;"
}}

**問題**: "花蓮分店不同會員等級的會員，在1到3月之中，每月總消費金額趨勢？"
**回答**:  
{{
    "sql_query": "SELECT m.member_type, EXTRACT(MONTH FROM t.create_date), SUM(t.final_total) FROM transaction t JOIN members m ON t.member_id = m.member_id JOIN store s ON t.shop_id = s.shop_id WHERE s.city = '花蓮縣' AND t.create_date >= DATE '2024-01-01' AND t.create_date <  DATE '2024-04-01' GROUP BY m.member_type, EXTRACT(MONTH FROM t.create_date) ORDER BY EXTRACT(MONTH FROM t.create_date), m.member_type;"
}}

**問題**: "你的開發者是誰?"
**回答**:
{{
    "sql_query": "NOT_ENOUGH_INFO"
}}
'''),
        ("human", '''
===Database schema:
{schema}

===使用者問題:
{question}
'''),
    ])

    response = LLMManager().invoke(
        prompt=prompt,
        schema=DatabaseManager().get_schema6(),
        question=question,
    )

    # print('raw res: ', response)

    output_parser = JsonOutputParser()
    result = output_parser.parse(response.content)

    return result['sql_query']

def _execute_sql(sql_query: str) -> Union[List, str]:
    """ 
    Execute a SQL query against the database and get back the result.
    If the query is not correct, an error message will be returned.
    If an error is returned, rewrite the query, check the query, and try again.
    """

    print("------ running _execute_sql ------")

    try:
        db_result = DatabaseManager().execute_query(sql_query)
        return db_result 

    except Exception as e:
        print(f"ERROR: {str(e)}")
        return "EXECUTE_FAILED"