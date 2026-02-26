from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.types import StreamWriter
from agent.utils.LLMManager import LLMManager
from agent.utils.graph_instructions import graph_instructions

def format_data_for_visualization(state: dict, writer: StreamWriter) -> Dict[str, Any]:
    """Format the data for the chosen visualization type, including legend and tooltip."""
    print("====== format_data_for_visualization ======")

    writer({"entered": "format_data_for_visualization"})

    question = state["question"]
    sql_query = state["sql_query"]
    db_results = state["db_results"]
    visualization = state["visualization"]
    print(f"question: {question}")
    print(f"sql_query: {sql_query}")
    print(f"db_results: {db_results}")
    print(f"visualization: {visualization}")

    # if db_results:
    #     print(f'$$ db_result 中每筆資料的長度: {len(db_results[0])}')
    # print(f'$$ db_result 的資料類型: {type(db_results)}')
    # print(f'db_result: {db_results}')
    if visualization == "none":
        return { "formatted_data_for_visualization": "none" }

    viz_code = _format_other_visualizations(visualization, question, sql_query, db_results)
    return { "formatted_data_for_visualization": viz_code }


def _format_other_visualizations(visualization, question, sql_query, db_results):
    # 根據visualization調用 graph_instructions.py 中的 instructions，加入 prompt 中
    instructions = graph_instructions[visualization]

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a Data expert who formats data according to the required needs. You are given the question asked by the user, it's sql query, the result of the query and the format you need to format it in."),
        ("human", """For the given question:
{question}\n\n
SQL query:
{sql_query}\n\n
DB's result:
{db_results}\n\n
Use the following example to structure the data:
{instructions}

The code must write in english, without any chinese in the code.
The code must include a tooltip and legend implemented with D3.js,
and if multiple colors are used, you must add a legend so users can identify each color in the chart.

Use this 10-color palette for all your data groups, in order:
#A6CEE3, #1F78B4, #B2DF8A, #33A02C, #FB9A99, #E31A1C, #FDBF6F, #FF7F00, #CAB2D6, #6A3D9A.

Please ensure there is sufficient padding between the chart area and the legend so that the legend does not overlap with any data elements.

Just give the string. Do not format it. And do not add backquote and "str" word in response
"""),
    ])
    response = LLMManager().invoke(prompt, question=question, sql_query=sql_query, db_results=db_results, instructions=instructions)

    print("response's content from llm:\n", response.content)

    # 轉成JSON輸出格式
    output_parser = StrOutputParser()

    # response是一種AIMessage()物件，我們只需要其中的content
    result = output_parser.parse(response.content)

    return result