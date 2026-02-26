import streamlit as st
from streamlit_option_menu import option_menu
from dotenv import load_dotenv
from dashboard import dashboard
from mobiviz import mobiviz

load_dotenv()
# os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]

st.set_page_config(
    layout="wide",
    page_title="Mobiviz"
)

class MultiApp:

    def __init__(self):
        self.apps = []

    def add_app(self, title, func):

        self.apps.append({
            "title": title,
            "function": func
        })

    def run():
        with st.sidebar:        
            app = option_menu(
                menu_title='Mobiviz',
                options=['Dashboard','Chat with Mobiviz'],
                icons=['house-fill','chat-fill'],
                menu_icon='robot',
                default_index=0
                )

        
        if app == "Dashboard":
            dashboard()
        if app == "Chat with Mobiviz":
            mobiviz()
    
    run()            