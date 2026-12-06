
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from preprocess import preprocess_text

# 設定訓練資料位置
file_path = Path(__file__).resolve().parent / "training_data.csv"

# 讀取 CSV 資料
df = pd.read_csv(file_path)

# 中文文字前處理
df["processed_question"] = df["question"].apply(preprocess_text)

# 建立 TF-IDF 特徵轉換器
vectorizer = TfidfVectorizer(
    tokenizer=str.split,
    token_pattern=None,
    ngram_range=(1, 2)
)

# 將文字轉換成數值特徵
X = vectorizer.fit_transform(df["processed_question"])

# 顯示資料基本資訊
print("===== TF-IDF 文字特徵轉換 =====")
print(f"資料總筆數：{len(df)}")
print(f"特徵數量：{X.shape[1]}")
print(f"矩陣大小：{X.shape}")

# 顯示前五筆文字前處理結果
print("\n===== 前五筆資料 =====")
print(df[["question", "processed_question", "label"]].head())

# 測試新問題
test_question = "忘記吃藥怎麼辦？"

processed = preprocess_text(test_question)

test_vector = vectorizer.transform([processed])

feature_names = vectorizer.get_feature_names_out()

print("\n===== 新問題特徵測試 =====")
print(f"原始問題：{test_question}")
print(f"斷詞結果：{processed}")

print("\n詞彙與 TF-IDF 權重：")

for index in test_vector.nonzero()[1]:
    print(f"{feature_names[index]}：{test_vector[0, index]:.4f}")

print("\nTF-IDF 特徵轉換成功！")
