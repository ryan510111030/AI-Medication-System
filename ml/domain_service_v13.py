import re
import unicodedata

VERSION = "1.3"


# =========================
# 用藥衛教相關關鍵字
# =========================

MEDICAL_KEYWORDS = [

    # 基本用藥詞彙
    "藥", "服藥", "用藥", "吃藥",
    "處方", "抗生素", "藥師",
    "藥袋", "藥錠", "膠囊",

    # 用藥安全
    "副作用", "不良反應",
    "抗藥性", "抗菌素",
    "漏服", "漏吃",
    "停藥", "劑量", "藥量",

    # 保健食品與中西藥
    "保健食品", "健康食品",
    "營養補充品", "營養補充劑",
    "保健產品", "中藥", "西藥",
    "草藥", "草本藥品",

    # 藥品劑型
    "腸溶錠", "緩釋錠", "控釋錠",
    "持續釋放錠", "舌下錠", "口溶錠",
    "咀嚼錠", "發泡錠", "口服液",
    "口服懸液", "栓劑",

    # V1.2 眼科用藥
    "眼藥水", "滴眼液", "點眼液",
    "滴眼劑", "點眼劑", "眼用製劑",
    "眼用凝膠", "眼用軟膏",
    "眼用藥品", "眼科用藥",

    # V1.2 其他用藥劑型
    "滴耳液", "滴耳劑",
    "鼻噴劑", "鼻滴劑",
    "吸入劑", "吸入型製劑",
    "經皮貼劑", "透皮貼劑",

    # V1.3 特殊釋放劑型
    "緩釋劑型", "控釋劑型",
    "腸溶劑型", "長效劑型",
    "持續釋放劑型", "延長釋放劑型",
    "緩釋製劑", "控釋製劑",
    "腸溶製劑", "長效製劑",
    "緩釋膠囊", "控釋膠囊",
    "腸溶膠囊", "長效錠",
    "持續釋放製劑", "延長釋放製劑",

    # V1.3 眼科用藥同義詞
    "眼用滴劑", "眼用滴液",
    "眼科滴劑", "眼科製劑",
    "眼用液劑", "眼用溶液",
    "眼用懸液", "點眼製劑",

    # V1.3 其他明確藥品劑型
    "口服懸浮液", "口服溶液",
    "口服錠劑", "口服製劑",
    "舌下含片", "吸入型粉劑",
    "吸入型氣霧劑", "經皮吸收貼片"
]


# =========================
# 統一問題格式
# =========================

def normalize_question(question):

    question = unicodedata.normalize(
        "NFKC", question
    )

    question = question.lower().strip()

    question = re.sub(r"\s+", "", question)

    return question


# =========================
# 衛教領域判斷
# =========================

def check_domain(question):

    if not isinstance(question, str):

        return {
            "allowed": False,
            "type": "invalid-question",
            "keywords": [],
            "message": "請輸入有效的衛教問題。"
        }

    question = normalize_question(question)

    if not question:

        return {
            "allowed": False,
            "type": "invalid-question",
            "keywords": [],
            "message": "請輸入衛教問題。"
        }

    matched_keywords = [
        keyword
        for keyword in MEDICAL_KEYWORDS
        if keyword in question
    ]

    matched_keywords = list(
        dict.fromkeys(matched_keywords)
    )

    if matched_keywords:

        return {
            "allowed": True,
            "type": "medical-education",
            "keywords": matched_keywords,
            "message": "屬於可能相關的用藥衛教問題。"
        }

    return {
        "allowed": False,
        "type": "out-of-scope",
        "keywords": [],
        "message": (
            "本系統主要提供用藥衛教相關資訊，"
            "請輸入與藥品或用藥安全相關的問題。"
        )
    }


# =========================
# 本機測試
# =========================

if __name__ == "__main__":

    print("=" * 60)
    print(f"Domain Gate 衛教領域判斷 V{VERSION}")
    print("=" * 60)

    while True:

        question = input("\n請輸入測試問題：")

        if question.lower().strip() == "exit":
            break

        result = check_domain(question)

        print("是否允許：", result["allowed"])
        print("問題類型：", result["type"])
        print("命中關鍵字：", result["keywords"])
        print("系統訊息：", result["message"])