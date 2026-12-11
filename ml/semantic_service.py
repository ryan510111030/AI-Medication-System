import json
import numpy as np
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity

try:
    from .embedding_service import get_embedding
except ImportError:
    from embedding_service import get_embedding


# =========================
# 路徑設定
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent

VECTOR_DIR = BASE_DIR / "data" / "vector_db"

VECTOR_PATH = VECTOR_DIR / "education_vectors.npy"

METADATA_PATH = VECTOR_DIR / "education_metadata.json"


# =========================
# 載入向量資料庫
# =========================

vectors = np.load(VECTOR_PATH, allow_pickle=False)

with open(
    METADATA_PATH,
    "r",
    encoding="utf-8"
) as file:

    metadata = json.load(file)

if vectors.shape != (len(metadata), 1024):
    raise ValueError("向量資料庫與衛教資料不一致")


# =========================
# 語意相似度檢索
# =========================

def retrieve_semantic(question, top_k=3):

    question = question.strip()

    if not question:
        return []

    # 將問題轉換成語意向量
    question_vector = get_embedding(question)

    # 計算餘弦相似度
    scores = cosine_similarity(
        [question_vector],
        vectors
    )[0]

    # 依照相似度排序
    ranked_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in ranked_indices:

        topic = metadata[index]

        results.append({
            "label": topic["label"],
            "title": topic["title"],
            "content": topic["content"],
            "simple": topic["simple"],
            "source": topic["source"],
            "url": topic["url"],
            "score": float(scores[index])
        })

    return results


# =========================
# 測試語意檢索功能
# =========================

if __name__ == "__main__":

    print("=" * 50)
    print("BGE-M3 智慧衛教語意檢索")
    print("=" * 50)

    print(f"衛教主題數量：{len(metadata)}")
    print(f"向量矩陣形狀：{vectors.shape}")

    while True:

        question = input("\n請輸入衛教問題：")

        if question.lower().strip() == "exit":
            break

        if not question.strip():
            continue

        try:

            results = retrieve_semantic(question)

            for i, result in enumerate(results, 1):

                print(f"\n第 {i} 筆相關資料")
                print(f"分類：{result['label']}")
                print(f"主題：{result['title']}")
                print(
                    f"語意相似度："
                    f"{result['score'] * 100:.2f}%"
                )
                print(f"衛教內容：{result['simple']}")

        except Exception as error:

            print(f"檢索失敗：{error}")