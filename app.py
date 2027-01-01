from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import sqlite3
import re
import io
import csv
from datetime import datetime
from collections import Counter

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_NAME = "meetings.db"

STOPWORDS = set("""
a an the and or but if while with without to from of in on at by for as is are was were be been being
it its this that these those i we you he she they them our your their his her my me us who what when
where why how can could should would will may might must do does did have has had not no yes so than
then also into about over under after before during up down out very just there here
""".split())

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                transcript TEXT NOT NULL,
                summary TEXT NOT NULL,
                action_items TEXT NOT NULL,
                key_points TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def clean_sentences(text):
    text = re.sub(r'\s+', ' ', text).strip()
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if len(s.strip()) > 0]

def summarize_text(text, sentence_limit=4):
    """Simple extractive summarizer: ranks transcript sentences by word frequency."""
    sentences = clean_sentences(text)
    if not sentences:
        return "No summary could be generated."

    words = re.findall(r"[A-Za-z']+", text.lower())
    useful = [w for w in words if w not in STOPWORDS and len(w) > 2]
    frequencies = Counter(useful)
    if not frequencies:
        return " ".join(sentences[:sentence_limit])

    max_freq = max(frequencies.values())
    scores = {}
    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(r"[A-Za-z']+", sentence.lower())
        score = sum(frequencies[w] / max_freq for w in sentence_words if w in frequencies)
        scores[index] = score / max(len(sentence_words), 1)

    chosen = sorted(scores, key=scores.get, reverse=True)[:sentence_limit]
    return " ".join(sentences[i] for i in sorted(chosen))

def extract_action_items(text):
    """Find sentences that appear to contain tasks or commitments."""
    action_words = (
        "will ", "need to ", "needs to ", "should ", "must ", "assign",
        "action item", "follow up", "send ", "prepare ", "complete ",
        "review ", "contact ", "schedule ", "deadline"
    )
    results = []
    for sentence in clean_sentences(text):
        lower = sentence.lower()
        if any(term in lower for term in action_words):
            results.append(sentence)
    return results[:12] or ["No clear action items detected. Add task words such as 'will', 'need to', or 'follow up' in the transcript."]

def extract_key_points(text, limit=6):
    sentences = clean_sentences(text)
    if not sentences:
        return []
    words = re.findall(r"[A-Za-z']+", text.lower())
    frequencies = Counter(w for w in words if w not in STOPWORDS and len(w) > 2)
    ranked = []
    for sentence in sentences:
        sentence_words = re.findall(r"[A-Za-z']+", sentence.lower())
        score = sum(frequencies[w] for w in sentence_words)
        ranked.append((score, sentence))
    ranked.sort(reverse=True)
    return [sentence for _, sentence in ranked[:limit]]

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        transcript = request.form.get("transcript", "").strip()
        if not title or not transcript:
            flash("Please enter both a meeting title and transcript.", "error")
            return redirect(url_for("index"))

        summary = summarize_text(transcript)
        actions = extract_action_items(transcript)
        points = extract_key_points(transcript)

        with get_db() as conn:
            cursor = conn.execute("""
                INSERT INTO meetings (title, transcript, summary, action_items, key_points, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, transcript, summary, "\n".join(actions), "\n".join(points),
                  datetime.now().strftime("%Y-%m-%d %H:%M")))
            meeting_id = cursor.lastrowid
        return redirect(url_for("result", meeting_id=meeting_id))

    return render_template("index.html")

@app.route("/meeting/<int:meeting_id>")
def result(meeting_id):
    with get_db() as conn:
        meeting = conn.execute("SELECT * FROM meetings WHERE id = ?", (meeting_id,)).fetchone()
    if meeting is None:
        flash("Meeting not found.", "error")
        return redirect(url_for("index"))
    return render_template("result.html", meeting=meeting,
                           actions=meeting["action_items"].splitlines(),
                           points=meeting["key_points"].splitlines())

@app.route("/history")
def history():
    with get_db() as conn:
        meetings = conn.execute("SELECT id, title, created_at FROM meetings ORDER BY id DESC").fetchall()
    return render_template("history.html", meetings=meetings)

@app.route("/delete/<int:meeting_id>", methods=["POST"])
def delete(meeting_id):
    with get_db() as conn:
        conn.execute("DELETE FROM meetings WHERE id = ?", (meeting_id,))
    flash("Meeting deleted.", "success")
    return redirect(url_for("history"))

@app.route("/export/<int:meeting_id>")
def export(meeting_id):
    with get_db() as conn:
        meeting = conn.execute("SELECT * FROM meetings WHERE id = ?", (meeting_id,)).fetchone()
    if meeting is None:
        flash("Meeting not found.", "error")
        return redirect(url_for("history"))

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Meeting", meeting["title"]])
    writer.writerow(["Created", meeting["created_at"]])
    writer.writerow([])
    writer.writerow(["Summary"])
    writer.writerow([meeting["summary"]])
    writer.writerow([])
    writer.writerow(["Action Items"])
    for item in meeting["action_items"].splitlines():
        writer.writerow([item])
    writer.writerow([])
    writer.writerow(["Key Points"])
    for item in meeting["key_points"].splitlines():
        writer.writerow([item])

    memory_file = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    memory_file.seek(0)
    return send_file(memory_file, mimetype="text/csv", as_attachment=True,
                     download_name=f"meeting-{meeting_id}-summary.csv")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
