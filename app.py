from flask import (
    Flask,
    render_template,
    request,
    url_for,
    flash,
    redirect,
    session,
)

import json
import os
import uuid

from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from routes.auth import auth_bp
from routes.tasks import tasks_bp, show_data
from storage import load_tasks, save_tasks

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")


app.register_blueprint(auth_bp)
app.register_blueprint(tasks_bp)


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


# @app.route("/test-500")
# def test_500():
#     result = 10 / 0
#     return str(result)


@app.route("/test")
def test():
    return "Flask is working!"


if __name__ == "__main__":
    app.run(debug=False, port=5002)
