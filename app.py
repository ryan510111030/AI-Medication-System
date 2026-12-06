from flask import jsonify
from ml.predict import predict_question
import json
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime, date
app = Flask(__name__)

DATABASE = "medication.db"


# 連接資料庫
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# 建立資料庫
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            time TEXT NOT NULL,
            note TEXT NOT NULL
        )
    """)

    # 建立服藥紀錄資料表
    conn.execute("""
        CREATE TABLE IF NOT EXISTS medication_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medication_id INTEGER NOT NULL,
            record_date TEXT NOT NULL,
            status TEXT NOT NULL,
            recorded_at TEXT NOT NULL,
            UNIQUE(medication_id, record_date),
            FOREIGN KEY (medication_id)
                REFERENCES medications(id)
        )
    """)

    conn.commit()
    conn.close()


# 系統首頁

# 系統首頁
@app.route("/")
def home():

    today = date.today().isoformat()

    conn = get_db_connection()

    # 計算目前用藥項目總數
    total_count = conn.execute("""
        SELECT COUNT(*)
        FROM medications
    """).fetchone()[0]

    # 計算今天已服用的數量
    taken_count = conn.execute("""
        SELECT COUNT(*)
        FROM medication_records
        WHERE record_date = ?
        AND status = '已服用'
        AND medication_id IN (
            SELECT id FROM medications
        )
    """, (today,)).fetchone()[0]

    # 計算今天稍後處理的數量
    later_count = conn.execute("""
        SELECT COUNT(*)
        FROM medication_records
        WHERE record_date = ?
        AND status = '稍後處理'
        AND medication_id IN (
            SELECT id FROM medications
        )
    """, (today,)).fetchone()[0]

    pending_count = total_count - taken_count - later_count

    conn.close()

    return render_template(
        "index.html",
        total_count=total_count,
        taken_count=taken_count,
        later_count=later_count,
        pending_count=pending_count
    )



# 用藥清單與新增藥品
@app.route("/medication", methods=["GET", "POST"])
def medication():

    # 使用者按下儲存按鈕
    if request.method == "POST":
        name = request.form.get("medicine_name", "").strip()
        time = request.form.get("medicine_time", "").strip()
        note = request.form.get("medicine_note", "").strip()

        # 確認欄位都有填寫
        if name and time and note:
            conn = get_db_connection()

            conn.execute(
                "INSERT INTO medications (name, time, note) VALUES (?, ?, ?)",
                (name, time, note)
            )

            conn.commit()
            conn.close()

        return redirect(url_for("medication"))

    # 讀取所有藥品
    conn = get_db_connection()

    medications = conn.execute(
        "SELECT * FROM medications ORDER BY time ASC"
    ).fetchall()

    conn.close()

    return render_template(
        "medication.html",
        medications=medications
    )


# 刪除藥品
@app.route("/medication/delete/<int:medicine_id>", methods=["POST"])
def delete_medication(medicine_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM medications WHERE id = ?",
        (medicine_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("medication"))


# 修改藥品
@app.route("/medication/edit/<int:medicine_id>", methods=["GET", "POST"])
def edit_medication(medicine_id):

    conn = get_db_connection()

    # 查詢要修改的藥品
    medicine = conn.execute(
        "SELECT * FROM medications WHERE id = ?",
        (medicine_id,)
    ).fetchone()

    # 找不到藥品
    if medicine is None:
        conn.close()
        return "找不到這筆藥品資料", 404

    # 使用者送出修改資料
    if request.method == "POST":

        name = request.form.get("medicine_name", "").strip()
        time = request.form.get("medicine_time", "").strip()
        note = request.form.get("medicine_note", "").strip()

        # 確認欄位都有填寫
        if not name or not time or not note:
            conn.close()
            return "請填寫所有欄位", 400

        # 更新資料庫
        conn.execute(
            """
            UPDATE medications
            SET name = ?, time = ?, note = ?
            WHERE id = ?
            """,
            (name, time, note, medicine_id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("medication"))

    conn.close()

    # 顯示修改頁面
    return render_template(
        "edit_medication.html",
        medicine=medicine
    )


# 用藥提醒頁面

# 用藥提醒頁面

# 用藥提醒頁面

# 用藥提醒頁面

# 用藥提醒頁面
@app.route("/reminder")
def reminder():

    today = date.today().isoformat()

    conn = get_db_connection()

    # 讀取用藥時程與今日狀態
    medications = conn.execute("""
        SELECT
            m.id,
            m.name,
            m.time,
            m.note,
            r.status,
            r.recorded_at
        FROM medications m
        LEFT JOIN medication_records r
            ON m.id = r.medication_id
            AND r.record_date = ?
        ORDER BY m.time ASC
    """, (today,)).fetchall()

    # 讀取今日服藥紀錄
    records = conn.execute("""
        SELECT
            m.name,
            m.time,
            r.status,
            r.recorded_at
        FROM medication_records r
        JOIN medications m
            ON r.medication_id = m.id
        WHERE r.record_date = ?
        ORDER BY r.recorded_at DESC
    """, (today,)).fetchall()

    # 計算今日用藥統計
    total_count = len(medications)

    taken_count = sum(
        1 for medicine in medications
        if medicine["status"] == "已服用"
    )

    later_count = sum(
        1 for medicine in medications
        if medicine["status"] == "稍後處理"
    )

    pending_count = total_count - taken_count - later_count

    conn.close()


    # 將 SQLite Row 轉換為一般字典
    medications = [dict(medicine) for medicine in medications]

    return render_template(
        "reminder.html",
        medications=medications,
        records=records,
        today=today,
        total_count=total_count,
        taken_count=taken_count,
        later_count=later_count,
        pending_count=pending_count
    )


    today = date.today().isoformat()

    conn = get_db_connection()

    # 讀取用藥時程與今日狀態
    medications = conn.execute("""
        SELECT
            m.id,
            m.name,
            m.time,
            m.note,
            r.status,
            r.recorded_at
        FROM medications m
        LEFT JOIN medication_records r
            ON m.id = r.medication_id
            AND r.record_date = ?
        ORDER BY m.time ASC
    """, (today,)).fetchall()

    # 讀取今天有操作紀錄的藥品
    records = conn.execute("""
        SELECT
            m.name,
            m.time,
            r.status,
            r.recorded_at
        FROM medication_records r
        JOIN medications m
            ON r.medication_id = m.id
        WHERE r.record_date = ?
        ORDER BY r.recorded_at DESC
    """, (today,)).fetchall()

    conn.close()

    return render_template(
        "reminder.html",
        medications=medications,
        records=records,
        today=today
    )


    today = date.today().isoformat()

    conn = get_db_connection()

    medications = conn.execute("""
        SELECT
            m.id,
            m.name,
            m.time,
            m.note,
            r.status,
            r.recorded_at
        FROM medications m
        LEFT JOIN medication_records r
            ON m.id = r.medication_id
            AND r.record_date = ?
        ORDER BY m.time ASC
    """, (today,)).fetchall()

    conn.close()

    return render_template(
        "reminder.html",
        medications=medications
    )


    # 連接 SQLite 資料庫
    conn = get_db_connection()

    # 讀取所有藥品，依照服藥時間排序
    medications = conn.execute(
        "SELECT * FROM medications ORDER BY time ASC"
    ).fetchall()

    conn.close()

    # 將藥品資料傳送到提醒頁面
    return render_template(
        "reminder.html",
        medications=medications
    )


# 記錄已服用
@app.route("/medication/taken/<int:medicine_id>", methods=["POST"])
def mark_taken(medicine_id):

    # 取得今天日期與目前時間
    today = date.today().isoformat()
    now = datetime.now().isoformat(timespec="seconds")

    conn = get_db_connection()

    # 確認藥品存在
    medicine = conn.execute(
        "SELECT id FROM medications WHERE id = ?",
        (medicine_id,)
    ).fetchone()

    if medicine is None:
        conn.close()
        return "找不到這筆藥品", 404

    # 儲存或更新今日服藥紀錄
    conn.execute("""
        INSERT INTO medication_records
        (medication_id, record_date, status, recorded_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(medication_id, record_date)
        DO UPDATE SET
            status = excluded.status,
            recorded_at = excluded.recorded_at
    """, (medicine_id, today, "已服用", now))

    conn.commit()
    conn.close()

    return redirect(url_for("reminder"))

# 稍後處理
@app.route("/medication/later/<int:medicine_id>", methods=["POST"])
def mark_later(medicine_id):

    today = date.today().isoformat()
    now = datetime.now().isoformat(timespec="seconds")

    conn = get_db_connection()

    # 確認藥品存在
    medicine = conn.execute(
        "SELECT id FROM medications WHERE id = ?",
        (medicine_id,)
    ).fetchone()

    if medicine is None:
        conn.close()
        return "找不到這筆藥品", 404

    # 新增或更新今日狀態
    conn.execute("""
        INSERT INTO medication_records
        (medication_id, record_date, status, recorded_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(medication_id, record_date)
        DO UPDATE SET
            status = excluded.status,
            recorded_at = excluded.recorded_at
    """, (medicine_id, today, "稍後處理", now))

    conn.commit()
    conn.close()

    return redirect(url_for("reminder"))

# 服藥歷史紀錄查詢
@app.route("/history")
def history():

    # 取得使用者選擇的日期，預設今天
    selected_date = request.args.get(
        "date", date.today().isoformat()
    )

    # 檢查日期格式
    try:
        date.fromisoformat(selected_date)
    except ValueError:
        selected_date = date.today().isoformat()

    conn = get_db_connection()

    # 查詢指定日期的服藥紀錄
    records = conn.execute("""
        SELECT
            m.name,
            m.time,
            r.status,
            r.recorded_at
        FROM medication_records r
        JOIN medications m
            ON r.medication_id = m.id
        WHERE r.record_date = ?
        ORDER BY r.recorded_at DESC
    """, (selected_date,)).fetchall()

    conn.close()

    return render_template(
        "history.html",
        records=records,
        selected_date=selected_date
    )

# AI 衛教輔助頁面

# AI 衛教輔助頁面

# =========================
# AI 衛教輔助頁面
# =========================

@app.route("/education")
def education():

    # 設定衛教 JSON 檔案位置
    file_path = Path(__file__).resolve().parent / "data" / "education.json"

    # 讀取衛教資料
    with open(file_path, "r", encoding="utf-8") as file:
        education_data = json.load(file)

    # 將衛教資料傳送至 HTML
    return render_template(
        "education.html",
        education_data=education_data
    )


# =========================
# AI 智慧衛教問答 API
# =========================

@app.route("/api/education/ask", methods=["POST"])
def education_ask():

    # 接收前端傳送的 JSON 資料
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "請提供正確的問題資料"
        }), 400

    question = data.get("question", "")

    # 檢查問題格式
    if not isinstance(question, str):
        return jsonify({
            "success": False,
            "message": "問題必須為文字"
        }), 400

    question = question.strip()

    # 檢查是否輸入問題
    if not question:
        return jsonify({
            "success": False,
            "message": "請輸入衛教問題"
        }), 400

    # 限制問題長度
    if len(question) > 200:
        return jsonify({
            "success": False,
            "message": "問題不可超過200個字"
        }), 400

    # 初步緊急症狀檢查
    
    # 緊急症狀與高風險用藥辨識
    emergency_words = [
        # 呼吸相關
        "呼吸困難", "不能呼吸", "喘不過氣",
        "呼吸不順", "呼吸急促", "窒息",

        # 意識相關
        "昏倒", "失去意識", "昏迷",
        "叫不醒", "抽搐",

        # 嚴重過敏反應
        "喉嚨腫", "喉嚨緊縮",
        "舌頭腫", "嘴唇腫", "過敏性休克",

        # 心血管相關
        "胸痛", "胸口劇痛",

        # 高風險用藥
        "藥物過量", "吃太多藥",
        "服藥過量", "吞了很多藥",
        "吃了過量的藥",

        # 嚴重出血
        "吐血", "大量出血"
    ]

    if any(word in question for word in emergency_words):

        return jsonify({
            "success": False,
            "message": (
                "您的問題可能涉及緊急醫療狀況。"
                "若正在發生上述嚴重症狀或疑似藥物過量，"
                "請立即尋求緊急醫療協助或撥打119。"
                "請勿等待AI回答而延誤就醫。"
            )
        })


    
    # =========================
    # 個人化醫療建議安全限制
    # =========================

    restricted_words = [
        # 藥物劑量調整
        "增加劑量", "減少劑量",
        "增加藥量", "減少藥量",
        "增加藥物劑量", "減少藥物劑量",
        "加倍吃", "吃兩倍", "加倍劑量",
        "一次吃幾顆", "一天吃幾顆",
        "吃幾毫克", "吃多少毫克",

        # 自行停藥
        "自行停藥", "自己停藥",
        "可以停藥", "直接停藥",
        "不用吃藥", "停止服藥",

        # 個人化藥物選擇
        "我該吃什麼藥",
        "我應該吃什麼藥",
        "推薦我吃什麼藥",
        "幫我開藥",
        "幫我換藥",
        "適合我的藥",

        # 個人化醫療判斷
        "幫我診斷",
        "我得了什麼病",
        "我是不是得了",
        "幫我判斷病情",

        # 藥物交互作用
        "這兩種藥可以一起吃",
        "這兩個藥可以一起吃",
        "這些藥可以混著吃"
    ]

    if any(word in question for word in restricted_words):

        return jsonify({
            "success": False,
            "message": (
                "您的問題可能涉及個人化醫療建議、"
                "藥物劑量調整或用藥安全判斷。"
                "本系統無法提供個人化診斷及處方建議。"
                "請勿自行增加、減少或停止使用藥物，"
                "建議攜帶藥袋並諮詢醫師或藥師。"
            )
        })

    # =========================
    # 用藥相關問題檢查
    # =========================

    medical_words = [
        "藥", "服用", "服藥", "吃藥",
        "用藥", "劑量", "藥袋", "處方",
        "抗生素", "抗藥性", "副作用",
        "不良反應", "過敏", "漏服",
        "補吃", "停藥", "錠劑", "膠囊",
        "藥師", "藥品", "保存期限"
    ]

    if not any(word in question for word in medical_words):

        return jsonify({
            "success": False,
            "message": (
                "目前本系統僅支援用藥相關衛教問題。"
                "請提供與藥品、服藥或用藥安全相關的問題。"
            )
        })

    # =========================
    # 使用自主訓練的 AI 模型
    # =========================

    result = predict_question(question)

    label = result["label"]
    confidence = result["confidence"]

    # 未知文字特徵檢查
    if not result["has_features"]:

        return jsonify({
            "success": False,
            "message": (
                "目前的AI模型尚未學習到相關問題，"
                "請重新描述，或直接諮詢藥師。"
            )
        })

    # 設定最低信心門檻
    CONFIDENCE_THRESHOLD = 0.60

    # 低信心拒答
    if confidence < CONFIDENCE_THRESHOLD:

        return jsonify({
            "success": False,
            "message": (
                "目前AI無法可靠辨識您的問題。"
                "為了避免提供錯誤的衛教資訊，"
                "建議您重新描述問題，或諮詢醫師及藥師。"
            ),
            "confidence": round(confidence * 100, 2)
        })


    # 讀取衛教知識庫
    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "education.json"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        education_data = json.load(file)

    # 取得對應的衛教內容
    topic = education_data.get(label)

    if not topic:
        return jsonify({
            "success": False,
            "message": "目前沒有相關衛教資料"
        })

    # 回傳 AI 分類與衛教資訊
    return jsonify({
        "success": True,
        "question": question,
        "label": label,
        "confidence": round(confidence * 100, 2),
        "title": topic["title"],
        "content": topic["content"],
        "answer": topic["simple"],
        "source": topic["source"],
        "url": topic["url"],
        "disclaimer": "本系統僅提供一般衛教資訊，不可取代醫師或藥師的專業建議。"
    })


# 啟動 Flask 網站前，先初始化資料庫
init_db()

if __name__ == "__main__":
    app.run(debug=True)
