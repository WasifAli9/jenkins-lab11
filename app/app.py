import os
import time

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "devops-assignment3")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL",
    "mysql+pymysql://todo:todo123@db:3306/todo_db",
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    done = db.Column(db.Boolean, default=False, nullable=False)


def wait_for_database(retries: int = 30, delay: int = 2) -> None:
    last_error = None
    for _ in range(retries):
        try:
            with app.app_context():
                db.create_all()
            return
        except Exception as exc:  # pragma: no cover - startup resilience
            last_error = exc
            time.sleep(delay)
    raise RuntimeError(f"Database not ready: {last_error}")


@app.route("/")
def index():
    tasks = Task.query.order_by(Task.id.desc()).all()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    if not title:
        flash("Task title cannot be empty.")
        return redirect(url_for("index"))

    db.session.add(Task(title=title))
    db.session.commit()
    flash("Task added successfully.")
    return redirect(url_for("index"))


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id: int):
    task = Task.query.get_or_404(task_id)
    task.done = True
    db.session.commit()
    flash("Task marked as complete.")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "ok"}, 200


if __name__ == "__main__":
    wait_for_database()
    app.run(host="0.0.0.0", port=5000)
