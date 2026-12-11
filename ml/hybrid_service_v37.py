import re
import unicodedata

try:
    from .rag_service import retrieve_knowledge
    from .semantic_service import retrieve_semantic
except ImportError:
    from rag_service import retrieve_knowledge
    from semantic_service import retrieve_semantic


# =========================
# Hybrid RAG V3.7
# =========================

VERSION = "3.7"

TFIDF_WEIGHT = 0.20
SEMANTIC_WEIGHT = 0.80

SEMANTIC_THRESHOLD = 0.58
KEYWORD_THRESHOLD = 0.55

TOPIC_BOOST = 0.10
POPULATION_BOOST = 0.15


# =========================
# 特定族群設定
# =========================

POPULATION_LABELS = [
    "elderly-medication",
    "child-medication",
    "pregnancy-medication"
]


# =========================
# V3.7 同義詞正規化
# =========================

SYNONYM_MAP = {
    "抗藥性": [
        "抗藥菌", "耐藥性", "耐藥菌",
        "抗藥菌株", "抗藥"
    ],

    "副作用": [
        "嗜睡", "倦怠", "服藥後不適",
        "吃藥後不舒服", "服藥後的不適"
    ],

    "茶配藥": [
        "奶茶", "鮮奶茶", "茶飲", "紅茶", "綠茶"
    ],

    "高齡者": [
        "銀髮族", "銀髮", "年邁",
        "高齡族群", "年長族群"
    ],

    "孕婦": [
        "準媽媽", "妊娠", "孕期",
        "懷孕期間"
    ],

    "眼藥水": [
        "滴眼液", "眼用藥品",
        "眼用製劑", "眼用藥物"
    ],

    "中藥": [
        "草藥", "漢方", "本草",
        "中草藥"
    ],

    "葡萄柚": [
        "西柚"
    ],

    "柚類": [
        "柚子", "文旦", "柚類水果"
    ],

    "飯後": [
        "餐後", "吃完飯後"
    ],

    "飯前": [
        "餐前", "吃飯之前"
    ],

    "用餐時間": [
        "隨餐", "搭配餐點",
        "進食時間", "餐點"
    ],

    "用藥清單": [
        "服藥清單", "藥物清單",
        "藥品清單", "用藥列表"
    ],

    "他人處方": [
        "親友處方", "親戚提供的處方",
        "朋友的處方", "家人的處方"
    ],

    "不明藥品": [
        "標示不清", "沒有清楚標示",
        "無標籤", "沒有標籤"
    ]
}


# =========================
# 主題關鍵字設定
# =========================

TOPIC_KEYWORDS = {

    "safe-use": [
        "別人的藥", "他人的藥",
        "家人的藥", "別人吃剩",
        "他人處方", "來路不明",
        "來源不明", "不明藥品",
        "借藥", "共用藥品",
        "親友的藥", "親友處方",
        "親戚提供的處方",
        "標示不清", "沒有清楚標示",
        "無標籤", "沒有標籤",
        "共用處方"
    ],

    "storage": [
        "保存", "存放", "冷藏",
        "冰箱", "潮濕", "陽光",
        "高溫", "浴室", "室溫",
        "存放環境", "保存環境",
        "儲存", "乾燥"
    ],

    "instructions": [
        "藥袋", "藥袋資訊",
        "使用方法", "用法",
        "藥品標示", "用藥說明",
        "藥袋說明", "服藥指示"
    ],

    "antibiotics": [
        "抗生素", "抗藥性",
        "細菌感染", "抗藥",
        "耐藥性", "抗藥菌",
        "耐藥菌", "抗藥菌株"
    ],

    "side-effects": [
        "副作用", "不良反應",
        "服藥後不舒服",
        "嗜睡", "倦怠",
        "服藥後不適",
        "服藥後的不適",
        "吃藥後不舒服",
        "不適紀錄", "不適反應"
    ],

    "missed-dose": [
        "忘記吃藥", "忘記服藥",
        "漏吃", "漏服", "補吃",
        "錯過服藥", "忘了吃藥",
        "忘了服藥", "錯過用藥"
    ],

    "drug-interaction": [
        "交互作用", "相同成分",
        "重複用藥", "多種藥品",
        "多種藥物", "用藥清單",
        "服藥清單", "藥物清單",
        "合併用藥", "同時用藥",
        "藥品清單", "用藥列表"
    ],

    "drug-allergy": [
        "藥物過敏", "藥品過敏",
        "紅疹", "過敏反應",
        "藥物過敏史", "藥品過敏史",
        "過敏體質", "藥物過敏紀錄"
    ],

    "expired-drugs": [
        "過期", "有效期限",
        "廢棄藥品", "剩餘藥品",
        "丟棄藥品", "保存期限",
        "使用期限", "有效日期",
        "保存效期", "效期",
        "超過期限", "超過有效期",
        "超過保存期", "藥品回收"
    ],

    "food-interaction": [
        "葡萄柚", "果汁",
        "牛奶", "茶配藥",
        "食物交互作用", "柚子",
        "柚類", "文旦", "西柚",
        "柚類水果", "食物影響",
        "奶茶", "鮮奶茶", "茶飲", "紅茶", "綠茶", "乳製品"
    ],

    "tablet-splitting": [
        "磨粉", "剝半", "切半",
        "弄碎", "磨碎", "腸溶錠",
        "緩釋錠", "緩釋藥錠",
        "壓碎", "碾碎", "剝開膠囊"
    ],

    "meal-timing": [
        "空腹", "飯前", "飯後",
        "餐前", "餐後", "用餐時間",
        "隨餐", "餐點", "進食時間",
        "搭配餐點", "吃飯時間"
    ],

    "alcohol-interaction": [
        "酒精", "酒類", "啤酒",
        "紅酒", "飲酒", "喝酒",
        "烈酒", "含酒精飲料"
    ],

    "chronic-medication": [
        "慢性病", "慢性疾病",
        "長期服藥", "慢性處方",
        "長期用藥", "慢性病用藥",
        "慢性病處方"
    ],

    "elderly-medication": [
        "老人", "老年人", "年長者",
        "高齡者", "長輩", "年紀大",
        "銀髮族", "銀髮", "年邁",
        "高齡族群", "年長族群"
    ],

    "child-medication": [
        "兒童", "小孩", "小朋友",
        "幼兒", "嬰兒", "孩童",
        "學童", "兒童用藥"
    ],

    "pregnancy-medication": [
        "懷孕", "孕婦", "哺乳",
        "母乳", "備孕", "準媽媽",
        "妊娠", "孕期", "懷孕期間"
    ],

    "eye-drops": [
        "眼藥水", "點眼藥",
        "眼藥水瓶口", "滴眼液",
        "眼用藥品", "眼用製劑",
        "眼用藥物", "點眼睛"
    ],

    "herbal-interaction": [
        "中藥", "西藥",
        "中西藥", "中醫",
        "草藥", "漢方", "本草",
        "中草藥", "中藥材"
    ],

    "supplements": [
        "保健食品", "健康食品",
        "營養補充品", "營養補充劑",
        "保健產品", "營養補充",
        "維生素", "維他命", "魚油",
        "營養品", "膳食補充品"
    ]
}


# =========================
# 語境衝突設定
# =========================

CONFLICT_PHRASES = {

    "storage": [
        "保存期限",
        "保存效期",
        "保存期"
    ],

    "instructions": [
        "沒有清楚標示",
        "標示不清",
        "沒有標籤",
        "無標籤"
    ]
}


# V3.7: vocabulary expansion, without changing safety or domain gates.
EXTRA_TERMS = {
    "safe-use": ["剩餘處方", "剩下的處方", "購藥來源", "來歷不明", "來源可靠"],
    "storage": ["曝曬", "曬太陽", "日曬", "車內", "車裡"],
    "antibiotics": ["濫用抗生素", "抗生素濫用", "抗菌素"],
    "side-effects": ["吃藥後頭暈", "服藥後頭暈", "用藥後頭暈"],
    "food-interaction": ["蜂蜜", "蜂蜜水", "飲料配藥"],
    "tablet-splitting": ["腸溶錠外層", "腸溶錠外衣", "腸溶衣", "緩釋劑型", "控釋劑型", "壓碎"],
    "chronic-medication": ["長期用藥者", "長期用藥管理", "規律服藥"],
    "elderly-medication": ["年長病人", "年長患者", "年長人士"],
    "eye-drops": ["眼用滴劑", "點眼液", "眼用懸液"],
    "herbal-interaction": ["中西醫", "中西醫同時", "中西醫併用"]
}
for label, terms in EXTRA_TERMS.items():
    TOPIC_KEYWORDS[label].extend(terms)

SYNONYM_MAP["藥品保存"] = ["曝曬", "曬太陽", "日曬", "車內", "車裡"]
SYNONYM_MAP["不明藥品"].extend(["來歷不明", "來路不明"])
SYNONYM_MAP["食物交互作用"] = ["蜂蜜水", "蜂蜜送服", "蜂蜜配藥"]
SYNONYM_MAP["腸溶錠"] = ["腸溶衣", "腸溶外層", "腸溶錠的外層"]
SYNONYM_MAP["緩釋錠"] = ["緩釋劑型", "控釋劑型"]
SYNONYM_MAP["眼藥水"].extend(["眼用滴劑", "點眼液", "眼用懸液"])
SYNONYM_MAP["高齡者"].extend(["年長病人", "年長患者", "年長人士"])
SYNONYM_MAP["中藥"].extend(["中西醫同時", "中西醫併用"])
SYNONYM_MAP["副作用"].extend(["吃藥後頭暈", "服藥後頭暈", "用藥後頭暈"])

# =========================
# 問題正規化
# =========================

def normalize_question(question):

    question = unicodedata.normalize(
        "NFKC", question
    )

    question = question.strip().lower()

    return re.sub(r"\s+", "", question)


# =========================
# 同義詞查詢擴充
# =========================

def expand_question(question):

    normalized = normalize_question(question)

    expanded_terms = []

    for standard_word, synonyms in SYNONYM_MAP.items():

        if standard_word in normalized:
            continue

        if any(
            synonym in normalized
            for synonym in synonyms
        ):
            expanded_terms.append(standard_word)

    if re.search(r"(服藥|吃藥|用藥)後.{0,12}(不適|不舒服|異常反應)", normalized):
        if "副作用" not in normalized:
            expanded_terms.append("副作用")

    expanded_terms = list(
        dict.fromkeys(expanded_terms)
    )

    if not expanded_terms:
        return question, []

    expanded_question = (
        question + " " + " ".join(expanded_terms)
    )

    return expanded_question, expanded_terms


# =========================
# 語境衝突處理
# =========================

def resolve_context_conflict(question, label):

    phrases = CONFLICT_PHRASES.get(label, [])

    filtered_question = question

    for phrase in sorted(
        phrases,
        key=len,
        reverse=True
    ):

        filtered_question = filtered_question.replace(
            phrase,
            " "
        )

    return filtered_question


# =========================
# 主題加權計算
# =========================

def calculate_topic_boost(question, label):

    question = normalize_question(question)

    filtered_question = resolve_context_conflict(
        question,
        label
    )

    keywords = TOPIC_KEYWORDS.get(label, [])

    matched_keywords = [
        keyword
        for keyword in keywords
        if keyword in filtered_question
    ]

    matched_keywords = list(
        dict.fromkeys(matched_keywords)
    )

    if not matched_keywords:
        return 0.0, []

    if label in POPULATION_LABELS:
        return POPULATION_BOOST, matched_keywords

    return TOPIC_BOOST, matched_keywords


# =========================
# Hybrid RAG V3.7
# =========================

def retrieve_hybrid(question, top_k=3):

    if not isinstance(question, str):
        return []

    question = question.strip()

    if not question:
        return []

    if top_k <= 0:
        return []

    # V3.7 同義詞擴充
    expanded_question, expanded_terms = (
        expand_question(question)
    )

    # TF-IDF 關鍵字檢索
    tfidf_results = retrieve_knowledge(
        expanded_question,
        top_k=20
    )

    # BGE-M3：保留原始查詢，並補充擴充查詢的候選
    semantic_results = retrieve_semantic(question, top_k=20)
    if expanded_terms:
        by_label = {item["label"]: item for item in semantic_results}
        for item in retrieve_semantic(expanded_question, top_k=20):
            label = item["label"]
            # 只有命中主題詞的候選才採用擴充語意分數
            _, matched = calculate_topic_boost(expanded_question, label)
            if matched and (label not in by_label or item["score"] > by_label[label]["score"]):
                by_label[label] = item
        semantic_results = list(by_label.values())

    tfidf_scores = {
        item["label"]: item["score"]
        for item in tfidf_results
    }

    results = []

    for item in semantic_results:

        label = item["label"]

        tfidf_score = tfidf_scores.get(
            label,
            0.0
        )

        semantic_score = item["score"]

        # 主題加權
        boost_score, matched_keywords = (
            calculate_topic_boost(
                expanded_question,
                label
            )
        )

        # 動態語意門檻
        if matched_keywords:
            threshold = KEYWORD_THRESHOLD
            if tfidf_score >= 0.20 and any(len(word) >= 4 for word in matched_keywords):
                threshold = 0.52
        else:
            threshold = SEMANTIC_THRESHOLD

        # 保留原本語意門檻
        if semantic_score < threshold:
            continue

        # 混合檢索分數
        hybrid_score = (
            TFIDF_WEIGHT * tfidf_score
            + SEMANTIC_WEIGHT * semantic_score
        )

        # 最終排序分數
        final_score = min(
            hybrid_score + boost_score,
            1.0
        )

        result = item.copy()

        result["tfidf_score"] = tfidf_score
        result["semantic_score"] = semantic_score
        result["hybrid_score"] = hybrid_score

        result["topic_boost"] = boost_score
        result["matched_keywords"] = matched_keywords
        result["threshold"] = threshold

        result["expanded_question"] = expanded_question
        result["expanded_terms"] = expanded_terms

        result["final_score"] = final_score
        result["score"] = final_score

        results.append(result)

    results.sort(
        key=lambda item: item["final_score"],
        reverse=True
    )

    return results[:top_k]


# =========================
# 本機測試
# =========================

if __name__ == "__main__":

    print("=" * 60)
    print(f"Hybrid RAG 智慧衛教檢索 V{VERSION}")
    print("=" * 60)

    print(f"TF-IDF 權重：{TFIDF_WEIGHT * 100:.0f}%")
    print(f"BGE-M3 權重：{SEMANTIC_WEIGHT * 100:.0f}%")

    print(
        f"一般語意門檻："
        f"{SEMANTIC_THRESHOLD * 100:.0f}%"
    )

    print(
        f"關鍵字語意門檻："
        f"{KEYWORD_THRESHOLD * 100:.0f}%"
    )

    print("同義詞擴充：已啟用")
    print("語境衝突處理：已啟用")

    while True:

        question = input("\n請輸入衛教問題：")

        if question.lower().strip() == "exit":
            break

        if not question.strip():
            continue

        try:

            expanded_question, expanded_terms = (
                expand_question(question)
            )

            print(f"\n原始問題：{question}")
            print(f"擴充問題：{expanded_question}")
            print(f"新增同義詞：{expanded_terms}")

            results = retrieve_hybrid(question)

            if not results:

                print("目前沒有足夠的相關衛教資料")
                continue

            for i, result in enumerate(results, 1):

                print(f"\n第 {i} 筆相關資料")

                print(f"分類：{result['label']}")
                print(f"主題：{result['title']}")

                print(
                    f"TF-IDF 分數："
                    f"{result['tfidf_score'] * 100:.2f}%"
                )

                print(
                    f"BGE-M3 分數："
                    f"{result['semantic_score'] * 100:.2f}%"
                )

                print(
                    f"使用語意門檻："
                    f"{result['threshold'] * 100:.2f}%"
                )

                print(
                    f"原始混合分數："
                    f"{result['hybrid_score'] * 100:.2f}%"
                )

                print(
                    f"主題加權："
                    f"{result['topic_boost'] * 100:.2f}"
                    f" 個百分點"
                )

                print(
                    f"命中關鍵字："
                    f"{result['matched_keywords']}"
                )

                print(
                    f"最終排序分數："
                    f"{result['final_score'] * 100:.2f}%"
                )

                print(
                    f"衛教內容：{result['simple']}"
                )

        except Exception as error:

            print(f"檢索失敗：{error}")