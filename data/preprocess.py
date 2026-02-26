import pandas as pd
import numpy as np

# 1. 讀取原始 CSV（根據實際路徑調整）
df = pd.read_csv('MobilesDataset.csv', encoding='utf-8')

# 2. 去除重複列
df = df.drop_duplicates()

# —— 在此插入預處理步驟 —— 

# 針對 Front Camera，只保留第一個符合「數字 + MP」的片段
df['Front Camera'] = (
    df['Front Camera']
      .astype(str)
      .str.extract(r'(\d+\.?\d*\s*MP)', expand=False)
      .str.replace(r'\s+', '', regex=True)  # 清除可能的空格，例如 “12 MP” → “12MP”
)

# 針對 Back Camera，同樣只保留第一顆鏡頭
df['Back Camera'] = (
    df['Back Camera']
      .astype(str)
      .str.extract(r'(\d+\.?\d*\s*MP)', expand=False)
      .str.replace(r'\s+', '', regex=True)
)

# # RAM: 只保留最後一個符合「數字+GB」
df['RAM'] = (
    df['RAM']
      .astype(str)
      .str.findall(r'(\d+\.?\d*\s*GB)')               # 抓出所有符合的片段
      .apply(lambda lst: lst[-1] if lst else np.nan) # 取最後一個
      .str.replace(r'\s+', '', regex=True)           # 去掉空格，例如 "12 GB" → "12GB"
)

# —— 預處理結束，接著才做後續的重複值與數值欄位清洗 ——

# 3. 處理「售價」欄位：去除非數字字元（單位、逗號），並轉為浮點數
price_cols = [c for c in df.columns if 'price' in c.lower()]
for col in price_cols:
    df[col] = (
        df[col].astype(str)
            .str.replace(r'[^\d\.]', '', regex=True)   # 刪除非數字與小數點
            .replace('', np.nan)                        # 空字串轉 NaN
            .astype('Float64')                          # 轉為可接受缺值的浮點數
    )

# 4. 定義不要清洗的欄位
protected = {
    'launched Year',
    'Model Name',
    'Company Name',    # 請確認名稱是否與 CSV 欄位吻合
    'Processor'
} | set(price_cols)

# 5. 自動找出可清洗的文字欄位（object dtype），並排除 protected
to_clean = [
    c for c in df.select_dtypes(include='object').columns 
    if c not in protected
]

# 6. 清洗這些欄位：去除所有非數字字元，只保留第一個小數點，轉浮點
for col in to_clean:
    s = df[col].astype(str)
    s = s.str.replace(r'[^\d\.]', '', regex=True)        # 刪非數字/點
    s = s.str.replace(r'\.(?=.*\.)', '', regex=True)      # 多餘小數點移除
    df[col] = s.replace('', np.nan).astype('Float64')    # 空字串→NaN，再轉浮點

# 7. （選用）將清洗結果寫回 CSV
df.to_csv('cleaned_mobiles_dataset.csv', index=False)