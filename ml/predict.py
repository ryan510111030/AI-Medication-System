
import joblib
from pathlib import Path
from ml.preprocess import preprocess_text

# 設定模型檔案位置
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "education_model.joblib"
VECTORIZER_PATH = BASE_DIR / "tfidf_vectorizer.joblib"

# 載入訓練好的 AI 模型
model = joblib.load(MODEL_PATH)

# 載入 TF-IDF 轉換器
vectorizer = joblib.load(VECTORIZER_PATH)


# AI 問題分類函式
def predict_question(question):

    # 中文文字前處理
    processed = preprocess_text(question)

    # 轉換成 TF-IDF 特徵
    question_vector = vectorizer.transform([processed])

    # AI 預測分類
    prediction = model.predict(question_vector)[0]

    # 取得模型信心分數
    probabilities = model.predict_proba(question_vector)[0]

    confidence = float(max(probabilities))

    # 回傳預測結果
    return {
        "label": str(prediction),
        "confidence": confidence,
        "has_features": question_vector.nnz > 0
    }


# 測試 AI 預測功能
if __name__ == "__main__":

    print("===== AI 衛教模型測試 =====")
    print("輸入 exit 可以結束程式")

    while True:

        question = input("\n請輸入衛教問題：").strip()

        if question.lower() == "exit":
            print("結束 AI 測試")
            break

        if not question:
            print("請輸入問題！")
            continue

        result = predict_question(question)

        print(f"AI 預測分類：{result['label']}")
        print(f"模型信心分數：{result['confidence']:.2%}")
        print(f"具有已知文字特徵：{result['has_features']}")
