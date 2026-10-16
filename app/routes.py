from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from .storage import load_todos, save_todos, generate_id

main = Blueprint("main", __name__)


@main.route("/")
def index():
    todos = load_todos()
    return render_template("index.html", todos=todos)


@main.route("/add", methods=["POST"])
def add_todo():
    title = request.form.get("title", "").strip()
    if title:
        todos = load_todos()
        todos.append({
            "id": generate_id(todos),
            "title": title,
            "done": False,
        })
        save_todos(todos)
    return redirect(url_for("main.index"))


@main.route("/toggle/<int:todo_id>", methods=["POST"])
def toggle_todo(todo_id):
    todos = load_todos()
    for todo in todos:
        if todo["id"] == todo_id:
            todo["done"] = not todo["done"]
            break
    save_todos(todos)
    return redirect(url_for("main.index"))


@main.route("/delete/<int:todo_id>", methods=["POST"])
def delete_todo(todo_id):
    todos = load_todos()
    todos = [t for t in todos if t["id"] != todo_id]
    save_todos(todos)
    return redirect(url_for("main.index"))


# --- Health check endpoint (penting untuk DevOps/monitoring) ---
@main.route("/health")
def health():
    return jsonify({"status": "ok", "service": "devops-mlops-todolist"}), 200
