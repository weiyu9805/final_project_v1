from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.types import StreamWriter
from agent.utils.LLMManager import LLMManager

def format_result(state: dict, writer: StreamWriter) -> dict:
    """Choose an appropriate response for user's question."""

    print("===============================================")
    print("執行format_result函式!")

    writer({"entered": "format_result"})

    question = state["question"]
    db_results = state["db_results"]

    prompt = ChatPromptTemplate.from_messages([
        ("system", '''您是一位人工智慧助手，可以將資料庫查詢結果格式化為人類可讀的回應。根據查詢結果對使用者的問題給出結論。不要以 markdown 格式給出答案。
'''),
        ("human", '''
===使用者問題:
{question}

===資料庫執行結果
{db_results}

請依上述邏輯進行判斷並生成英文答案'''),
    ])

    # messages必須要提供給LLM，讓他知道上下文，否則LLM會一直call同個tool
    response = LLMManager().invoke(prompt=prompt, question=question, db_results=db_results)

    print('response_content: ', response.content)

    output_parser = StrOutputParser()

    result = output_parser.parse(response.content)  # response是一種AIMessage()物件，我們只需要其中的content

    return {"answer": result}