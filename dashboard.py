from flask import Flask, render_template, jsonify
import sqlite3

app = Flask(__name__)


def get_data(limit=50):
    with sqlite3.connect("monitoring.db") as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name, type, status, details, timestamp
            FROM results
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        return cursor.fetchall()


# -------------------------------
# HTML Dashboard
# -------------------------------
@app.route("/")
def index():
    data = get_data(20)
    return render_template("index.html", data=data)


# -------------------------------
# API endpoint for charts
# -------------------------------
@app.route("/api/results")
def api_results():
    rows = get_data(50)

    # Convert DB rows → JSON format
    data = []
    for r in rows:
        data.append({
            "name": r[0],
            "type": r[1],
            "status": r[2],
            "details": r[3],
            "timestamp": r[4]
        })

    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)