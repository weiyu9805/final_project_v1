import streamlit as st
import pandas as pd
import os
import time
import streamlit.components.v1 as components
from agent.graph import create_workflow

BASE_DIR = os.path.dirname(__file__)
csv_path = os.path.join(BASE_DIR, "data", "cleaned_mobiles_dataset.csv")
df = pd.read_csv(csv_path)

def mobiviz():
    st.title("Mobiviz")
    st.markdown("""
    The QA system is powered by **ChatGPT** and utilizes Retrieval-Augmented Generation **(RAG)** to enhance its responses. It retrieves data from a PostgreSQL database, which is populated by importing data from the following CSV files.
    """, unsafe_allow_html=False)
    st.dataframe(df, height=300)

    md = """
    ---
    #### Bar  
    1. How many distinct phone models does each brand (Company Name) have?  
    2. What is the average battery capacity by brand?  
    3. What is the average launch price in the USA by brand?  
    #### Horizontal Bar   
    1. Top 5 heaviest phones and their weights.  
    2. Top 5 largest screen-size models.  
    3. Top 3 highest-priced models in each country (Pakistan, India, China, USA, Dubai).
    #### Line  
    1. Yearly trend of average USA launch price.   
    2. Yearly trend of average battery capacity.  
    3. Yearly trend of total phone model count.
    #### Pie   
    1. Proportion of each processor type in the Vivo mobiles.  
    2. Distribution of models by launch year as percentages of the whole.  
    3. Proportion of front-camera megapixel categories (e.g., 8–12 MP, > 12 MP).
    #### Scatter  
    1. Relationship between phone weight and battery capacity.  
    2. Distribution of RAM versus USA launch price.  
    3. Correlation between battery capacity and RAM size.
    #### Bubble Scatter  
    1. What is the relationship between mobile weight and battery capacity among all smartphone models from various brands? Use bubble size to encode the USA launch price, and bubble color to differentiate brands. Identify the models that offer either the longest battery life for the same weight or the lightest weight with the highest battery capacity and best value for money.
    2. Let’s create a bubble scatter plot show mobile weight, battery capacity, China launch price, three brands (Vivo, Oppo, onePlus).
    3. Let’s create a bubble scatter plot to show apple's mobiles's info with back-camera MP on the X-axis, front-camera MP on the Y-axis, bubble size encoding India launch price, and bubble color encoding battery capacity.
    #### Radar  
    1. Compare average performance of three major brands (e.g., Apple, Samsung, Oppo) across five metrics: RAM, Battery Capacity, Mobile Weight, Screen Size, Back-Camera MP. 
    2. Compare average metrics for different launch years (e.g., 2019 vs. 2020 vs. 2021) across the five dimensions.  
    3. Analyze the top-5 RAM models in a multi-dimensional radar chart showing differences in Weight, Battery Capacity, Screen Size, Back-Camera MP, and Front-Camera MP.
    ---
    """
    st.markdown(md, unsafe_allow_html=False)

    # 初始化聊天歷史
    if "chat_history" not in st.session_state:
        # 每筆元素都是 dict: {"role": "user"/"assistant", "type": "markdown"/"html", "content": "..."}
        st.session_state.chat_history = []

    # 顯示所有歷史訊息
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.chat_message("user").markdown(msg["content"])
        else:  # assistant
            if msg["type"] == "markdown":
                st.chat_message("assistant").markdown(msg["content"])
            else:
                components.html(msg["content"], height=650, scrolling=True)

    # 使用者輸入
    if prompt := st.chat_input("Enter your prompt:"):
        # 把使用者輸入加入歷史
        st.session_state.chat_history.append({
            "role": "user",
            "type": "markdown",
            "content": prompt
        })
        st.chat_message("user").markdown(prompt)

        # st.spinner("", show_time=True)
        with st.status("Mobiviz is analyzing your request...", expanded=False) as status:
            try:
                start = time.perf_counter()

                initial_input = {"question": prompt}

                graph = create_workflow().compile()

                final_result = {}

                # stream_mode有很多種，可以一一探索
                # stream_mode=["updates", "messages"] -> 可以同時使用多種 stream_mode
                # stream_mode="updates" -> 當 state 更新時，就會 print 出 event
                # event = {'choose_visualization': {'visualization': 'pie'}}
                # stream_mode="messages" -> LLM 生成一個 token 就包成 message_chunck
                # [一直瘋狂輸出] message_chunck = ('messages', (AIMessageChunk(content='</', additional_kwargs={}, response_metadata={}, id='run-70c74444-164c-4b40-8af2-4c89c9bd886c'), {'langgraph_step': 4, 'langgraph_node': 'format_data_for_visualization', 'langgraph_triggers': ['choose_visualization'], 'langgraph_path': ('__pregel_pull', 'format_data_for_visualization'), 'langgraph_checkpoint_ns': 'format_data_for_visualization:1ed7a4eb-e6fd-9f19-e9bb-670d7c78a319', 'checkpoint_ns': 'format_data_for_visualization:1ed7a4eb-e6fd-9f19-e9bb-670d7c78a319', 'ls_provider': 'openai', 'ls_model_name': 'gpt-4o-mini', 'ls_model_type': 'chat', 'ls_temperature': 0.0}))
                for mode, payload in graph.stream(initial_input, stream_mode=["custom", "updates"]):
                    print(f"mode: {mode}")
                    print(f"payload: {payload}")
                    if mode == "custom":
                        if payload["entered"] == "generate_sql_and_execute":
                            st.markdown("<small>Retrieving data from PostgreSQL database...</small>", unsafe_allow_html=True)
                            status.update(label="Retrieving data from PostgreSQL database...", expanded=False)
                        if payload["entered"] == "choose_visualization":
                            st.markdown("<small>Determining suitable visualization type...</small>", unsafe_allow_html=True)
                            status.update(label="Determining suitable visualization type...", expanded=False)
                        if payload["entered"] == "format_result":
                            st.markdown("<small>Generating the answer...</small>", unsafe_allow_html=True)
                            status.update(label="Generating the answer...", expanded=False)
                        if payload["entered"] == "format_data_for_visualization":
                            st.markdown("<small>Creating the visualization chart...</small>", unsafe_allow_html=True)
                            status.update(label="Creating the visualization chart...", expanded=False)
                    else:
                        for _, v in payload.items():
                            for k_, v_ in v.items():
                                final_result[k_] = v_
                
                # 跳出 for-loop => LangGraph 執行結束
                total = time.perf_counter() - start  # Spinner 結束後，計算總耗時
                status.update( label=f"Analysis complete! Total time taken: {total:.2f} seconds!", state="complete", expanded=False)
                st.balloons()

            except Exception as e:
                err_msg = f"LLM processing error: {e}"
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "type": "markdown",
                    "content": err_msg
                })
                st.error(err_msg, icon="🚨")

        # final_result = graph.invoke(initial_input)

        answer = final_result.get("answer", "Empty Dict Key")
        chart = final_result.get("formatted_data_for_visualization", "Empty Dict Key")
        
        st.session_state.chat_history.append({
            "role": "assistant",
            "type": "markdown",
            "content": answer
        })
        st.chat_message("assistant").markdown(answer)

        print(f"chart:\n{chart}")

        if isinstance(chart, str) and chart not in ("Empty Dict Key", "none", ""):
            print("有生成網頁")
            st.session_state.chat_history.append({
                "role": "assistant",
                "type": "html",
                "content": chart 
            })
            components.html(chart, height=650, scrolling=True)
        else:
            print("沒有生成網頁")