def should_continue(state: dict) -> str:
    print('---判斷走哪裡? (should_continue)---')

    if state["sql_query"] == "NOT_ENOUGH_INFO":
        print('<NOT_ENOUGH_INFO，資料庫找不到與問題相符的資料>')
        return "END"
    elif state["db_results"] == "LOOP_EXECUTE_FAILED":
        print('<LOOP_EXECUTE_FAILED，SQL 生成錯誤超過指定次數>')
        return "END"
    else:
        print('<不是NOT_ENOUGH_INFO，選擇繼續執行>')
        return "CONTINUE"