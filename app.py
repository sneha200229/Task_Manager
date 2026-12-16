from flask import (
    Flask,
    render_template,
    request,
    url_for,
    flash,
    redirect,
    session,
    jsonify,
)

import json
import os
import uuid

from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from routes.auth import auth_bp
from routes.tasks import tasks_bp, show_data
from storage import load_tasks, save_tasks
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")


app.register_blueprint(auth_bp)
app.register_blueprint(tasks_bp)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
db = SQLAlchemy(app)


class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    # one user can have multiple tasks
    tasks = db.relationship("Task", back_populates="user")


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(50), nullable=False)
    desc = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(50), nullable=False, default="Pending")
    priority = db.Column(db.String(50), nullable=False, default="Medium")
    attachment = db.Column(db.String(255), nullable=True)

    # foregin key connecting task to its owner
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    # each task belongs to one user
    user = db.relationship("User", back_populates="tasks")


@app.route("/createUser", methods=["POST"])
def create():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    user = User(name=name, email=email, password=password)
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "user created successfully", "user_id": user.id})


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@app.route("/")
def home():
    tasks = load_tasks()
    username = session.get("username")
    if not username:
        return redirect(url_for("auth.login"))
    current_user_id = session.get("user_id")
    user_tasks = [task for task in tasks if task.get("user_id") == current_user_id]
    return show_data("index.html", user_tasks)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(error):
    return render_template("500.html"), 500


@app.route("/test-500")
def test_500():
    result = 10 / 0
    return str(result)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=False, port=5002)
