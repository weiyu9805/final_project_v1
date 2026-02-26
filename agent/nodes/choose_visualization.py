from typing import Dict
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.types import StreamWriter
from agent.utils.LLMManager import LLMManager

def choose_visualization(state: dict, writer: StreamWriter) -> Dict:
    """Choose an appropriate visualization for the data."""

    print("------ running _choose_visualization ------")

    writer({"entered": "choose_visualization"})

    question = state["question"]
    sql_query = state["sql_query"]
    db_results = state["db_results"]

    # 包含2個role: system & human
    prompt = ChatPromptTemplate.from_messages([
        ("system", '''
When a user presents a question along with the corresponding SQL query and its results, recommend the most suitable chart type based on data characteristics and user intent. Use the following chart types and scenarios:
- bar: Best for comparing multiple categories or displaying discrete data across categories when there are more than two categories. Use for questions like "What are the sales figures for each product?" or "How do city populations compare?".
- horizontal_bar: Ideal for comparing a small number of categories (usually ≤ 3) or when differences between categories are large. Use for questions like "Compare revenue of Product A and B." or "How do the populations of two cities compare?".
- pie: Ideal for showing the relative proportions of categories within a whole. Use for questions like "What percentage of total sales does each product represent?" or "How is website traffic distributed across sources."
- line: Suitable for visualizing trends over continuous time or continuous variables. Use when both X and Y axes represent continuous data, especially time series. Use for questions like "What is the trend in website visits over the past year?" or "How has the average temperature changed over the last decade?".
- scatter: Useful for exploring relationships or distributions between two numerical variables. When both axes are continuous and you want to identify correlations, clusters, or outliers. Use for questions like "Is there a relationship between advertising spend and sales?" or "How do height and weight correlate?".
- bubble_scatter: Extends scatter plots by encoding additional variables in bubble size and/or color. Use for questions like "Plot weight vs. battery capacity, with bubble size representing price and color representing RAM." or "Visualize city GDP vs. population, with unemployment rate as bubble size." or "What percentage of total revenue comes from each product?"
- radar: Ideal for comparing multiple entities across several dimensions simultaneously. Use for questions like "Compare three smartphone brands across camera, screen, battery, and CPU performance specs." or "Visualize multi-attribute performance of different models."

Usage Examples:
- "What are the sales figures for each product?" → bar
- "Compare revenue of Product A and B." → horizontal_bar
- "What is the monthly average revenue trend?" → line
- "Show product market share percentages." → pie
- "Is there correlation between ad spend and revenue?" → scatter
- "Visualize city population, GDP, and unemployment rate." → bubble_scatter
- "Compare brands across CPU, RAM, battery, and screen specs." → radar

If the question does not require a visualization or chart to assist the answer, return "none."

只能從 ["bar", "horizontal_bar", "pie", "line", "scatter", "bubble_scatter", "radar", "none"] 中挑一個視覺化種類當作回覆答案，不加入額外解釋 Markdown。
'''),
        ("human", '''
===User question:
{question}\n\n
===SQL query:
{sql_query}\n\n
===Query results:
{results}'''),
    ])

    response = LLMManager().invoke(prompt=prompt, question=question, sql_query=sql_query, results=db_results)

    output_parser = StrOutputParser()

    print('raw res of visualization type: ', response.content)

    # response是一種AIMessage()物件，我們只需要其中的content
    result = output_parser.parse(response.content)

    return { "visualization": result }