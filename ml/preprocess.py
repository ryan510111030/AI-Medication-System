
import jieba
import re
import unicodedata

# 加入衛教相關專有名詞
medical_words = [
    "抗生素",
    "抗藥性",
    "副作用",
    "不良反應",
    "藥物過敏",
    "服藥時間",
    "用法用量",
    "保存期限",
    "呼吸困難",
    "處方藥",
    "忘記服藥",
    "忘記吃藥",
    "藥袋",
    "藥師",
    "漏服",
    "補吃"
]

for word in medical_words:
    jieba.add_word(word)


# 中文文字前處理
def preprocess_text(text):

    # 統一全形及半形文字
    text = unicodedata.normalize("NFKC", str(text))

    # 英文字母轉為小寫
    text = text.lower()

    # 移除標點符號及特殊符號
    text = re.sub(
        r"[^\u4e00-\u9fffA-Za-z0-9\s]",
        " ",
        text
    )

    # 中文斷詞
    words = jieba.lcut(text)

    # 移除空白
    words = [
        word.strip()
        for word in words
        if word.strip()
    ]

    # 將斷詞結果以空格連接
    return " ".join(words)


# 測試中文斷詞功能
if __name__ == "__main__":

    test_questions = [
        "忘記吃藥怎麼辦？",
        "藥品可以放冰箱嗎？",
        "感冒一定要吃抗生素嗎？",
        "吃藥後出現副作用怎麼辦？",
        "如何閱讀藥袋資訊？",
        "可以自行增加藥量嗎？"
    ]

    print("===== 中文文字前處理測試 =====")

    for question in test_questions:

        result = preprocess_text(question)

        print(f"\n原始問題：{question}")
        print(f"斷詞結果：{result}")
