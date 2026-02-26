from langgraph.graph import StateGraph, END
from agent.state import State
from agent.nodes.generate_sql_and_execute import generate_sql_and_execute
from agent.nodes.dummy_node import dummy_node
from agent.nodes.choose_visualization import choose_visualization
from agent.nodes.format_data_for_visualization import format_data_for_visualization
from agent.nodes.format_result import format_result
from agent.edges.conditional_edges import should_continue

def create_workflow() -> StateGraph:
    """Create and configure the workflow graph."""
    # 建立 callback manager 並註冊 handler
    # callback_manager = CallbackManager([StreamingCallback()])

    # 建構 StateGraph，並啟用 streaming
    workflow = StateGraph(State)

    # Add nodes to the graph
    workflow.add_node("generate_sql_and_execute", generate_sql_and_execute)
    workflow.add_node("dummy_node", dummy_node)
    workflow.add_node("choose_visualization", choose_visualization)
    workflow.add_node("format_result", format_result)
    workflow.add_node("format_data_for_visualization", format_data_for_visualization)

    # Define edges
    workflow.add_conditional_edges(
        "generate_sql_and_execute",
        should_continue,
        { "CONTINUE": "dummy_node", "END": END }
    )
    workflow.add_edge("dummy_node", "format_result")
    workflow.add_edge("dummy_node", "choose_visualization")
    workflow.add_edge("choose_visualization", "format_data_for_visualization")
    workflow.add_edge("format_data_for_visualization", END)
    workflow.add_edge("format_result", END)

    # 設置起始 node
    workflow.set_entry_point("generate_sql_and_execute")

    return workflow