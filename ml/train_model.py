import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from preprocess import preprocess_text

# 設定資料檔案位置
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "training_data.csv"

# 讀取訓練資料
df = pd.read_csv(DATA_PATH)

# 中文文字前處理
df["processed_question"] = df["question"].apply(
    preprocess_text
)

# 取得不重複的基礎問題群組
groups = df[["group_id", "label"]].drop_duplicates()

# 依照群組分割訓練集與測試集
train_groups, test_groups = train_test_split(
    groups,
    test_size=0.2,
    random_state=42,
    stratify=groups["label"]
)

# 建立訓練集
train_df = df[
    df["group_id"].isin(train_groups["group_id"])
].copy()

# 建立測試集
test_df = df[
    df["group_id"].isin(test_groups["group_id"])
].copy()

# 訓練資料與標籤
X_train = train_df["processed_question"]
y_train = train_df["label"]

# 測試資料與標籤
X_test = test_df["processed_question"]
y_test = test_df["label"]

# 檢查群組是否重複
overlap = set(train_df["group_id"]) & set(
    test_df["group_id"]
)

assert not overlap, "訓練集與測試集群組重複！"

# 顯示資料分割結果
print("===== AI 模型資料準備 =====")

print(f"資料總筆數：{len(df)}")
print(f"訓練集筆數：{len(X_train)}")
print(f"測試集筆數：{len(X_test)}")

print("\n===== 訓練集類別分布 =====")
print(y_train.value_counts())

print("\n===== 測試集類別分布 =====")
print(y_test.value_counts())

print(f"\n重複群組數量：{len(overlap)}")

print("\n資料分割成功！")

# =========================
# TF-IDF 特徵轉換
# =========================

vectorizer = TfidfVectorizer(
    tokenizer=str.split,
    token_pattern=None,
    ngram_range=(1, 2)
)

# 使用訓練集建立文字特徵
X_train_tfidf = vectorizer.fit_transform(X_train)

# 使用相同的轉換器處理測試集
X_test_tfidf = vectorizer.transform(X_test)

print("\n===== TF-IDF 特徵轉換 =====")
print(f"訓練集矩陣：{X_train_tfidf.shape}")
print(f"測試集矩陣：{X_test_tfidf.shape}")


# =========================
# 建立 AI 分類模型
# =========================

model = LogisticRegression(
    max_iter=1000,
    random_state=42
)

# 正式訓練 AI 模型
print("\n===== 開始訓練 AI 模型 =====")

model.fit(X_train_tfidf, y_train)

print("AI 模型訓練成功！")


# =========================
# 測試 AI 預測功能
# =========================

test_questions = [
    "我忘記吃藥了怎麼辦",
    "藥品可以放冰箱嗎",
    "感冒需要吃抗生素嗎",
    "吃藥後出現紅疹怎麼辦",
    "我看不懂藥袋上的資訊",
    "可以自己增加藥物劑量嗎"
]

print("\n===== AI 問題分類測試 =====")

for question in test_questions:

    # 中文文字前處理
    processed = preprocess_text(question)

    # 轉換成 TF-IDF 特徵
    question_vector = vectorizer.transform([processed])

    # AI 預測分類
    prediction = model.predict(question_vector)[0]

    # 取得模型預測機率
    probability = model.predict_proba(question_vector)[0]
    confidence = max(probability)

    print(f"\n使用者問題：{question}")
    print(f"AI 預測分類：{prediction}")
    print(f"模型信心分數：{confidence:.2%}")

# =========================
# AI 模型評估
# =========================

# 使用測試集進行預測
y_pred = model.predict(X_test_tfidf)

# 計算模型評估指標
accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    average="macro",
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    average="macro",
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    average="macro",
    zero_division=0
)

# 顯示模型評估結果
print("\n===== AI 模型評估結果 =====")

print(f"準確率 Accuracy：{accuracy:.2%}")
print(f"精確率 Precision：{precision:.2%}")
print(f"召回率 Recall：{recall:.2%}")
print(f"F1-score：{f1:.2%}")

# 計算正確與錯誤筆數
correct = (y_test == y_pred).sum()
incorrect = len(y_test) - correct

print(f"\n測試資料總筆數：{len(y_test)}")
print(f"預測正確筆數：{correct}")
print(f"預測錯誤筆數：{incorrect}")

# 顯示各類別詳細評估報告
print("\n===== 各類別分類報告 =====")

print(
    classification_report(
        y_test,
        y_pred,
        digits=4,
        zero_division=0
    )
)

# =========================
# 繪製 AI 模型混淆矩陣
# =========================

# 設定類別順序
labels = [
    "safe-use",
    "storage",
    "instructions",
    "antibiotics",
    "side-effects",
    "missed-dose"
]

# 建立混淆矩陣
cm = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

# 建立圖表
fig, ax = plt.subplots(figsize=(10, 8))

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=labels
)

display.plot(
    cmap="Blues",
    values_format="d",
    ax=ax,
    colorbar=True
)

# 設定圖表標題
plt.title(
    "AI Medication Education - Confusion Matrix",
    fontsize=16
)

plt.xlabel("Predicted Label")
plt.ylabel("True Label")

plt.xticks(rotation=30, ha="right")

plt.tight_layout()

# 儲存混淆矩陣圖片
image_path = BASE_DIR / "confusion_matrix.png"

plt.savefig(
    image_path,
    dpi=300,
    bbox_inches="tight"
)

print("\n===== 混淆矩陣 =====")
print(cm)

print("\n混淆矩陣圖片儲存成功！")
print(f"儲存位置：{image_path}")

# 顯示圖表
# 關閉圖表並釋放資源
plt.close(fig)

# =========================
# 儲存 AI 模型
# =========================

# 設定模型儲存位置
model_path = BASE_DIR / "education_model.joblib"

# 設定 TF-IDF 儲存位置
vectorizer_path = BASE_DIR / "tfidf_vectorizer.joblib"

# 儲存訓練好的 AI 模型
joblib.dump(model, model_path)

# 儲存 TF-IDF 文字轉換器
joblib.dump(vectorizer, vectorizer_path)

# 顯示儲存結果
print("\n===== AI 模型儲存結果 =====")

print("AI 模型儲存成功！")
print(f"模型位置：{model_path}")

print("\nTF-IDF 轉換器儲存成功！")
print(f"轉換器位置：{vectorizer_path}")
