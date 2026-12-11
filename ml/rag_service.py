import json
import re
import jieba
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# =========================
# RAG 衛教知識檢索 V2.0
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_PATH = BASE_DIR / "data" / "education.json"


# =========================
# 中文同義詞字典
# =========================

SYNONYMS = {
    "藥品應該怎麼保存": "藥品保存方式",
    "藥品怎麼保存": "藥品保存方式",
    "藥品如何保存": "藥品保存方式",
    "藥品要怎麼保存": "藥品保存方式",
    "藥物怎麼保存": "藥品保存方式",
    "藥要怎麼保存": "藥品保存方式",
    "藥要放哪裡": "藥品保存方式",
    "藥品存放": "藥品保存方式",
    "吃飯前吃藥": "飯前服藥",
    "吃飯後吃藥": "飯後服藥",
    "飯前吃藥": "飯前服藥",
    "飯後吃藥": "飯後服藥",
    "空腹吃藥": "空腹服藥",
    "吃藥喝酒": "藥品與酒精",
    "吃藥可以喝酒": "藥品與酒精",
    "喝酒配藥": "藥品與酒精",
    "慢性病的藥": "慢性病用藥",
    "長期吃藥": "長期用藥",
    "老人吃藥": "高齡者用藥",
    "長輩吃藥": "高齡者用藥",
    "小孩吃藥": "兒童用藥",
    "小朋友吃藥": "兒童用藥",
    "懷孕吃藥": "懷孕用藥",
    "孕婦吃藥": "孕婦用藥",
    "哺乳吃藥": "哺乳期間用藥",
    "怎麼點眼藥水": "眼藥水使用",
    "如何點眼藥水": "眼藥水使用",
    "中藥和西藥一起吃": "中西藥併用",
    "中藥西藥一起吃": "中西藥併用",
    "中藥可以配西藥": "中西藥併用",
    "保健食品跟藥的差別": "保健食品與藥品",
    "保健食品和藥品的差別": "保健食品與藥品",
    "營養補充劑": "營養補充品",
    "不同的藥一起吃": "藥物交互作用",
    "不同藥一起吃": "藥物交互作用",
    "藥可以一起吃": "藥物交互作用",
    "藥物相沖": "藥物交互作用",
    "吃藥過敏": "藥品過敏",
    "服藥過敏": "藥品過敏",
    "過期的藥": "過期藥品",
    "過期的藥物": "過期藥品",
    "過期的藥品": "過期藥品",
    "藥過期": "藥品過期",
    "藥磨成粉": "藥錠磨粉",
    "藥磨粉": "藥錠磨粉",
    "藥切一半": "藥錠剝半",
    "藥切半": "藥錠剝半",
    "藥剝半": "藥錠剝半",
    "藥太大顆": "藥錠太大",
    "忘記吃藥": "忘記服藥",
    "忘了吃藥": "忘記服藥",
    "忘了服藥": "忘記服藥",
    "忘記用藥": "忘記服藥",
    "漏吃藥": "忘記服藥",
    "漏服藥物": "忘記服藥",
    "漏服": "忘記服藥",
    "漏吃": "忘記服藥",
    "吃藥": "服藥",
    "吞藥": "服藥",
    "放冰箱": "冷藏保存",
    "冰冰箱": "冷藏保存",
    "冰起來": "冷藏保存",
    "放冰箱裡": "冷藏保存",
    "藥物保存": "藥品保存",
    "保存藥物": "藥品保存",
    "保存藥品": "藥品保存",
    "藥物過期": "藥品過期",
    "藥物副作用": "藥品副作用",
    "藥物過敏": "藥品過敏",
    "藥袋看不懂": "藥袋資訊",
    "看不懂藥袋": "藥袋資訊",
    "藥袋說明": "藥袋資訊",
    "藥物有哪些副作用": "藥品副作用",
    "藥品有哪些副作用": "藥品副作用",
    "吃藥有什麼副作用": "藥品副作用",
    "服藥有什麼副作用": "藥品副作用",
    "有哪些副作用": "副作用",
    "有什麼副作用": "副作用",
}


# =========================
# 衛教主題關鍵字
# =========================

TOPIC_KEYWORDS = {
    "meal-timing": [
        "飯前服藥",
        "飯後服藥",
        "空腹服藥",
        "飯前",
        "飯後",
        "空腹",
        "餐前",
        "餐後"
    ],

    "alcohol-interaction": [
        "酒精",
        "喝酒",
        "飲酒",
        "啤酒",
        "紅酒",
        "藥品與酒精",
        "酒精交互作用"
    ],

    "chronic-medication": [
        "慢性病",
        "慢性病用藥",
        "慢性處方",
        "長期用藥",
        "規律服藥",
        "慢性病藥物"
    ],

    "elderly-medication": [
        "高齡者",
        "老人",
        "長輩",
        "老年人",
        "高齡者用藥",
        "老人用藥"
    ],

    "child-medication": [
        "兒童",
        "小朋友",
        "小孩",
        "幼兒",
        "兒童用藥",
        "兒童藥品",
        "兒童藥水",
        "專用量具"
    ],

    "pregnancy-medication": [
        "孕婦",
        "懷孕",
        "哺乳",
        "備孕",
        "懷孕用藥",
        "孕婦用藥",
        "哺乳期間"
    ],

    "eye-drops": [
        "眼藥水",
        "點眼藥水",
        "眼藥水使用",
        "眼藥水保存",
        "眼藥水瓶口",
        "點眼睛"
    ],

    "herbal-interaction": [
        "中藥",
        "西藥",
        "中西藥",
        "中西藥併用",
        "中西藥交互作用",
        "中藥與西藥"
    ],

    "supplements": [
        "保健食品",
        "健康食品",
        "營養補充品",
        "保健食品與藥品",
        "保健食品差異"
    ],
    "drug-interaction": [
        "藥物交互作用",
        "交互作用",
        "藥品一起吃",
        "多種藥品",
        "重複用藥",
        "合併用藥",
        "藥物相互影響"
    ],

    "drug-allergy": [
        "藥物過敏",
        "藥品過敏",
        "過敏反應",
        "過敏史",
        "皮疹",
        "皮膚紅腫"
    ],

    "expired-drugs": [
        "過期藥品",
        "藥品過期",
        "過期藥物",
        "剩餘藥品",
        "廢棄藥品",
        "丟棄藥品",
        "藥品回收"
    ],

    "food-interaction": [
        "食物交互作用",
        "藥品與食物",
        "開水",
        "牛奶",
        "果汁",
        "茶",
        "咖啡",
        "葡萄柚"
    ],

    "tablet-splitting": [
        "藥錠剝半",
        "藥錠磨粉",
        "藥錠切半",
        "藥品磨粉",
        "緩釋錠",
        "腸溶錠",
        "吞嚥困難",
        "藥錠太大"
    ],
    "safe-use": [
        "正確用藥",
        "用藥安全",
        "服藥方式",
        "用藥觀念",
        "用藥注意事項"
    ],

        "storage": [
        "藥品保存方式",
        "藥品保存",
        "藥物保存",
        "保存方式",
        "保存條件",
        "藥品存放",
        "陰涼乾燥",
        "冷藏保存",
        "冰箱",
        "高溫",
        "潮濕",
        "陽光直射"
    ],

    "instructions": [
        "藥袋",
        "藥袋資訊",
        "藥袋標示",
        "服藥時間",
        "飯前",
        "飯後",
        "睡前"
    ],

    "antibiotics": [
        "抗生素",
        "抗生素用藥",
        "抗藥性",
        "細菌感染",
        "抗生素療程"
    ],

    "side-effects": [
        "副作用",
        "藥品副作用",
        "藥品過敏",
        "不良反應",
        "藥物不良反應"
    ],

    "missed-dose": [
        "忘記服藥",
        "漏服",
        "漏吃",
        "忘記吃藥",
        "忘了吃藥",
        "補吃",
        "補服",
        "錯過服藥時間"
    ]
}


# =========================
# 過濾無意義詞彙
# =========================

STOP_WORDS = {
    "的", "了", "嗎", "呢", "啊",
    "請問", "我", "你", "他",
    "應該", "如何", "怎麼",
    "怎麼辦", "什麼", "可以",
    "是否", "要", "是", "有",
    "這個", "那個", "一下",
    "辦", "哪些", "哪種", "哪個",
    "注意", "怎樣", "還是"
}


# =========================
# 初始化自訂中文詞彙
# =========================

for keywords in TOPIC_KEYWORDS.values():

    for word in keywords:

        jieba.add_word(word, freq=100000)


for word in SYNONYMS.values():

    jieba.add_word(word, freq=100000)


# =========================
# 載入衛教知識庫
# =========================

def load_knowledge():

    with open(
        KNOWLEDGE_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# =========================
# 文字正規化
# =========================

def normalize_text(text):

    text = str(text).strip().lower()

    # 移除空白
    text = re.sub(r"\s+", "", text)

    # 長詞優先替換
    sorted_synonyms = sorted(
        SYNONYMS.items(),
        key=lambda item: len(item[0]),
        reverse=True
    )

    for original, replacement in sorted_synonyms:

        text = text.replace(
            original,
            replacement
        )

    return text


# =========================
# 中文斷詞
# =========================

def tokenize(text):

    text = normalize_text(text)

    words = jieba.lcut(text)

    return [
        word for word in words
        if word.strip()
        and word not in STOP_WORDS
        and re.search(
            r"[\u4e00-\u9fffA-Za-z0-9]",
            word
        )
    ]


# =========================
# 搜尋相關衛教資料
# =========================

def retrieve_knowledge(question, top_k=3):

    knowledge = load_knowledge()

    labels = []
    documents = []

    for label, topic in knowledge.items():

        keywords = TOPIC_KEYWORDS.get(
            label,
            []
        )

        # 原始衛教內容與擴充關鍵字
        text = "。".join([
            topic["title"],
            topic["content"],
            topic["simple"],
            "。".join(keywords)
        ])

        labels.append(label)
        documents.append(text)

    # 建立 TF-IDF 向量
    vectorizer = TfidfVectorizer(
        tokenizer=tokenize,
        token_pattern=None,
        lowercase=False,
        sublinear_tf=True
    )

    document_vectors = vectorizer.fit_transform(
        documents
    )

    # 使用者問題正規化
    normalized_question = normalize_text(
        question
    )

    # 問題轉換為向量
    question_vector = vectorizer.transform([
        normalized_question
    ])

    # 計算餘弦相似度
    scores = cosine_similarity(
        question_vector,
        document_vectors
    )[0]

    # 依相似度排序
    ranked_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in ranked_indices:

        if scores[index] <= 0:
            continue

        label = labels[index]
        topic = knowledge[label]

        results.append({

            "label": label,
            "title": topic["title"],
            "content": topic["content"],
            "simple": topic["simple"],
            "source": topic["source"],
            "url": topic["url"],
            "score": float(scores[index])

        })

    return results


# =========================
# RAG 檢索測試
# =========================

if __name__ == "__main__":

    print("=" * 45)
    print("RAG 智慧衛教知識檢索 V2.0")
    print("=" * 45)

    while True:

        question = input(
            "\n請輸入衛教問題："
        )

        if question.lower() == "exit":
            break

        if not question.strip():
            continue

        print(
            "正規化問題：",
            normalize_text(question)
        )

        print(
            "中文斷詞結果：",
            tokenize(question)
        )

        results = retrieve_knowledge(question)

        if not results:

            print("找不到相關衛教資料")
            continue

        for i, result in enumerate(results, 1):

            print(f"\n第 {i} 筆相關資料")
            print(f"分類：{result['label']}")
            print(f"主題：{result['title']}")
            print(f"相似度：{result['score'] * 100:.2f}%")
            print(f"衛教內容：{result['simple']}")