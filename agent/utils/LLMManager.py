from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
class LLMManager:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)

    # **kwargs => 將參數以鍵值對的形式傳入，而這些參數會自動封裝成一個字典
    # .format_messages() => 替換對話訊息中的參數
    def invoke(self, prompt: ChatPromptTemplate, **kwargs) -> str:
        messages = prompt.format_messages(**kwargs)
        response = self.llm.invoke(messages)
        return response