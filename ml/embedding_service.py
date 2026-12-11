
import json
import os
import urllib.request
import numpy as np

from dotenv import load_dotenv

load_dotenv()

# =========================
# AI 服務設定
# =========================

AI_PROVIDER = os.getenv(
    "AI_PROVIDER", "ollama"
).strip().lower()

OLLAMA_URL = os.getenv(
    "OLLAMA_EMBED_URL",
    "http://localhost:11434/api/embed"
)

MODEL_NAME = "bge-m3"

CF_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
CF_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

CF_MODEL = "@cf/baai/bge-m3"


# =========================
# Ollama 語意向量
# =========================

def get_ollama_embeddings(texts):

    payload = {
        "model": MODEL_NAME,
        "input": texts
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(
        request,
        timeout=180
    ) as response:

        result = json.loads(
            response.read().decode("utf-8")
        )

    return result["embeddings"]


# =========================
# Cloudflare 語意向量
# =========================

def get_cloudflare_embeddings(texts):

    if not CF_ACCOUNT_ID or not CF_API_TOKEN:
        raise ValueError(
            "尚未設定 Cloudflare 帳號或 API Token"
        )

    url = (
        "https://api.cloudflare.com/client/v4/"
        f"accounts/{CF_ACCOUNT_ID}/ai/run/{CF_MODEL}"
    )

    payload = {
        "text": texts
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {CF_API_TOKEN}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(
        request,
        timeout=120
    ) as response:

        result = json.loads(
            response.read().decode("utf-8")
        )

    if not result.get("success"):
        raise RuntimeError("Cloudflare 語意模型呼叫失敗")

    return result["result"]["data"]


# =========================
# 統一語意向量介面
# =========================

def get_embeddings(texts):

    if isinstance(texts, str):
        texts = [texts]

    if AI_PROVIDER == "cloudflare":

        embeddings = get_cloudflare_embeddings(texts)

    elif AI_PROVIDER == "ollama":

        embeddings = get_ollama_embeddings(texts)

    else:

        raise ValueError("不支援的 AI_PROVIDER")

    vectors = np.array(
        embeddings,
        dtype=np.float32
    )

    if vectors.shape != (len(texts), 1024):
        raise ValueError("語意向量維度或數量不正確")

    if not np.isfinite(vectors).all():
        raise ValueError("語意向量包含無效數值")

    return vectors


# =========================
# 取得單筆語意向量
# =========================

def get_embedding(text):

    return get_embeddings([text])[0]


# =========================
# 連線測試
# =========================

if __name__ == "__main__":

    print("=" * 50)
    print("BGE-M3 語意向量服務")
    print("=" * 50)

    print("AI 服務商：", AI_PROVIDER)

    try:

        vectors = get_embeddings([
            "忘記服藥",
            "藥品保存",
            "藥物副作用"
        ])

        print("向量矩陣形狀：", vectors.shape)
        print("向量維度：", vectors.shape[1])

        print("語意向量服務連線成功！")

    except Exception as error:

        print("執行失敗：", error)
