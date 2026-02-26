import streamlit as st
import streamlit.components.v1 as components
from dashboard_html import html_

def dashboard():
  st.toast("For a larger viewing area, try closing the sidebar on the left! ", icon="💡", )
  with st.container(border=True):
      components.html(html_, height=2100, scrolling=True)