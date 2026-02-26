from typing import Annotated
from typing_extensions import TypedDict
from typing import Union, Dict, List, Any

class State(TypedDict):
    # input value
    question: str
    
    # generate_sql_and_execute node's final result 
    sql_query: str
    db_results: Union[List[Any], str]

    # choose_visualization node's final result
    visualization: str

    # format_result node's final result
    answer: str

    # format_data_for_visualization node's final result
    formatted_data_for_visualization: str