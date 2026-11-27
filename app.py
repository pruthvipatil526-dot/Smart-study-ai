from flask import Flask, render_template, request, jsonify
from database import get_db, init_db
from chatbot import get_response

app = Flask(__name__)

# Create database tables
init_db()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Chatbot API
@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"reply": "Please enter a message."}), 400

    reply = get_response(message)

    return jsonify({"reply": reply})


# Get all tasks
@app.route("/tasks", methods=["GET"])
def get_tasks():

    conn = get_db()
    tasks = conn.execute(
        "SELECT * FROM tasks ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(task) for task in tasks])


# Add a task
@app.route("/tasks", methods=["POST"])
def add_task():

    data = request.get_json()

    title = data.get("title", "").strip()
    subject = data.get("subject", "").strip()
    due_date = data.get("due_date", "")

    if not title or not subject:
        return jsonify({"error": "Title and subject are required."}), 400

    conn = get_db()

    conn.execute(
        "INSERT INTO tasks (title, subject, due_date) VALUES (?, ?, ?)",
        (title, subject, due_date)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Task added successfully!"})


# Complete a task
@app.route("/tasks/<int:task_id>", methods=["PUT"])
def complete_task(task_id):

    conn = get_db()

    conn.execute(
        "UPDATE tasks SET completed = 1 - completed WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Task updated!"})


# Delete a task
@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Task deleted!"})


# Get notes
@app.route("/notes", methods=["GET"])
def get_notes():

    conn = get_db()

    notes = conn.execute(
        "SELECT * FROM notes ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(note) for note in notes])


# Save notes
@app.route("/notes", methods=["POST"])
def add_note():

    data = request.get_json()

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:
        return jsonify({"error": "Enter a title and note."}), 400

    conn = get_db()

    conn.execute(
        "INSERT INTO notes (title, content) VALUES (?, ?)",
        (title, content)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Note saved successfully!"})


# Delete notes
@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM notes WHERE id = ?",
        (note_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Note deleted!"})


# Quiz questions
QUESTIONS = [
    {
        "question": "What does Python use to display output?",
        "options": ["input()", "print()", "display()", "show()"],
        "answer": "print()"
    },
    {
        "question": "What does HTML stand for?",
        "options": [
            "Hyper Text Markup Language",
            "High Text Machine Language",
            "Hyper Tool Multi Language",
            "Home Text Markup Language"
        ],
        "answer": "Hyper Text Markup Language"
    },
    {
        "question": "Which language is used for styling webpages?",
        "options": ["Python", "CSS", "SQL", "Java"],
        "answer": "CSS"
    },
    {
        "question": "Which framework is used with Python for web development?",
        "options": ["Flask", "React", "Bootstrap", "jQuery"],
        "answer": "Flask"
    },
    {
        "question": "What does AI stand for?",
        "options": [
            "Automatic Internet",
            "Artificial Intelligence",
            "Advanced Input",
            "Applied Information"
        ],
        "answer": "Artificial Intelligence"
    }
]


@app.route("/quiz", methods=["GET"])
def get_quiz():

    # Do not send correct answers to the browser
    public_questions = []

    for question in QUESTIONS:
        public_questions.append({
            "question": question["question"],
            "options": question["options"]
        })

    return jsonify(public_questions)


@app.route("/quiz/submit", methods=["POST"])
def submit_quiz():

    data = request.get_json()
    answers = data.get("answers", [])

    if not isinstance(answers, list) or len(answers) != len(QUESTIONS):
        return jsonify({"error": "Please answer all quiz questions."}), 400

    score = 0

    for index, question in enumerate(QUESTIONS):
        if answers[index] == question["answer"]:
            score += 1

    conn = get_db()

    conn.execute(
        "INSERT INTO quiz_results (score, total) VALUES (?, ?)",
        (score, len(QUESTIONS))
    )

    conn.commit()
    conn.close()

    return jsonify({
        "score": score,
        "total": len(QUESTIONS),
        "message": "Quiz submitted successfully!"
    })


# Dashboard statistics
@app.route("/stats", methods=["GET"])
def stats():

    conn = get_db()

    total_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    completed_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed = 1"
    ).fetchone()[0]

    total_notes = conn.execute(
        "SELECT COUNT(*) FROM notes"
    ).fetchone()[0]

    conn.close()

    return jsonify({
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "total_notes": total_notes
    })


if __name__ == "__main__":
    app.run(debug=True)