from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB_NAME = "database.db"


# ========== DB helper ==========
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """建立資料表並塞一些示範資料。"""
    conn = get_db()
    c = conn.cursor()

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS training_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            title TEXT NOT NULL,
            date TEXT,
            duration_hours REAL,
            content TEXT,
            notes TEXT,
            resources TEXT,
            FOREIGN KEY(category_id) REFERENCES categories(id)
        )
        """
    )

    conn.commit()

    # 第一次建立時塞 3 個預設分類與幾筆訓練
    count = c.execute("SELECT COUNT(*) AS c FROM categories").fetchone()["c"]
    if count == 0:
        c.execute("INSERT INTO categories (name) VALUES (?)", ("跳舞",))
        c.execute("INSERT INTO categories (name) VALUES (?)", ("讀書",))
        c.execute("INSERT INTO categories (name) VALUES (?)", ("排球",))
        conn.commit()

        dance_id = c.execute(
            "SELECT id FROM categories WHERE name=?", ("跳舞",)
        ).fetchone()["id"]

        c.execute(
            """
            INSERT INTO training_records
            (category_id, title, date, duration_hours, content, notes, resources)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                dance_id,
                "基本律動練習",
                "2025-12-01",
                1.5,
                "暖身、律動、基本步伐反覆。",
                "膝蓋不要打直, 上半身放鬆",
                "示範影片|https://example.com/video1",
            ),
        )
        conn.commit()

    conn.close()


if not os.path.exists(DB_NAME):
    init_db()
else:
    # 確保資料表存在
    init_db()


# ========== Routes ==========

@app.route("/")
def index():
    """首頁：顯示所有分類卡片 + 新增卡片"""
    conn = get_db()
    c = conn.cursor()
    categories = c.execute("SELECT * FROM categories ORDER BY id").fetchall()
    conn.close()
    return render_template("index.html", categories=categories)


@app.route("/category/<int:cat_id>")
def category_page(cat_id):
    """分類內訓練細項頁"""
    conn = get_db()
    c = conn.cursor()
    category = c.execute(
        "SELECT * FROM categories WHERE id=?", (cat_id,)
    ).fetchone()
    if not category:
        conn.close()
        return redirect(url_for("index"))

    records = c.execute(
        """
        SELECT * FROM training_records
        WHERE category_id=?
        ORDER BY date DESC, id DESC
        """,
        (cat_id,),
    ).fetchall()
    conn.close()
    return render_template("category.html", category=category, records=records)


@app.route("/category/create", methods=["POST"])
def create_category():
    """新增分類（從首頁 + 表單送出）"""
    name = request.form.get("name", "").strip()
    if not name:
        return redirect(url_for("index"))
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO categories (name) VALUES (?)", (name,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/record/create/<int:cat_id>", methods=["POST"])
def create_record(cat_id):
    """在某分類底下新增訓練紀錄"""
    title = request.form.get("title", "").strip()
    if not title:
        return redirect(url_for("category_page", cat_id=cat_id))

    date = request.form.get("date", "").strip()
    duration = request.form.get("duration", "").strip()
    content = request.form.get("content", "").strip()
    notes = request.form.get("notes", "").strip()
    resources = request.form.get("resources", "").strip()

    try:
        duration_val = float(duration) if duration else None
    except ValueError:
        duration_val = None

    conn = get_db()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO training_records
        (category_id, title, date, duration_hours, content, notes, resources)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (cat_id, title, date, duration_val, content, notes, resources),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("category_page", cat_id=cat_id))


@app.route("/record/delete/<int:rec_id>/<int:cat_id>", methods=["POST"])
def delete_record(rec_id, cat_id):
    """刪除訓練紀錄"""
    conn = get_db()
    conn.execute("DELETE FROM training_records WHERE id=?", (rec_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("category_page", cat_id=cat_id))


if __name__ == "__main__":
    app.run(debug=True)
