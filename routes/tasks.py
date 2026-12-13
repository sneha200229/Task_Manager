from flask import (
    Flask,
    render_template,
    request,
    url_for,
    flash,
    redirect,
    session,
    Blueprint,
)
import json
import os, uuid
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from storage import save_tasks, tasks

tasks_bp = Blueprint("tsk", __name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def show_data(template_name, display_tasks):
    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task["status"] == "Completed")
    pending_tasks = sum(1 for task in tasks if task["status"] == "Pending")

    return render_template(
        template_name,
        tasks=display_tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        username=session.get("username"),
    )


@tasks_bp.route("/tasks")
def show_tasks():
    username = session.get("username")
    current_loggedin_user = session.get("user_id")

    if not username:
        return redirect(url_for("auth.login"))

    status = request.args.get("status")
    priority = request.args.get("priority")

    user_tasks = [
        task for task in tasks if task.get("user_id") == current_loggedin_user
    ]

    filtered_tasks = user_tasks

    if priority:
        filtered_tasks = [
            task
            for task in filtered_tasks
            if task["priority"].lower() == priority.lower()
        ]

    if status:
        filtered_tasks = [
            task for task in filtered_tasks if task["status"].lower() == status.lower()
        ]

    return show_data("tasks.html", filtered_tasks)


@tasks_bp.route("/tasks/<string:id>")
def show_task_byid(id):
    username = session.get("username")
    if not username:
        return redirect(url_for("auth.login"))
    for task in tasks:
        if task["id"] == id:
            return render_template("task_detail.html", task=task)
    return "Task not found", 404


# route to add new task
@tasks_bp.route("/tasks/add", methods=["GET", "POST"])
def taskadd():
    username = session.get("username")
    if not username:
        return redirect(url_for("auth.login"))
    if request.method == "POST":
        title = request.form.get("title")
        desc = request.form.get("description")
        status = request.form.get("status")
        priority = request.form.get("priority")
        attachment = request.files.get("attachment")  # retrieve uploaded file

        filename = None  # because adding an attachment is optional in your add task page. so that dictionary still can contain none
        if (
            attachment and attachment.filename
        ):  # A user might click the file upload field but submit the form without selecting a file.
            # In that case, Flask can provide an empty file object with an empty filename.
            filename = secure_filename(attachment.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)  # construct the file path
            attachment.save(
                filepath
            )  # This is the line that performs the actual upload to your server's filesystem.
        # new_id = max((task["id"] for task in tasks), default=0) + 1
        new_task = {
            "id": str(uuid.uuid4()),
            "user_id": session["user_id"],
            "user_name": session["username"],
            "title": title,
            "description": desc,
            "status": status,
            "priority": priority,
            "attachment": filename,
        }
        tasks.append(new_task)
        save_tasks()
        flash("Task added succesffully!")
        return redirect(url_for("tsk.show_tasks"))
    return render_template("add_task.html")


@tasks_bp.route("/tasks/<string:id>/edit", methods=["GET", "POST"])
def editTask(id):
    username = session.get("username")
    if not username:
        return redirect(url_for("auth.login"))
    task = next((t for t in tasks if t["id"] == id), None)
    if task is None:
        return "Task not found", 404
    if request.method == "POST":
        task["description"] = request.form.get("description")
        task["status"] = request.form.get("status")
        task["priority"] = request.form.get("priority")
        save_tasks()
        return redirect(url_for("tsk.show_tasks"))
    return render_template("editTask.html", task=task)


@tasks_bp.route("/tasks/<string:id>/delete", methods=["GET", "POST"])
def deleteTask(id):
    username = session.get("username")
    if not username:
        return redirect(url_for("auth.login"))
    global tasks
    tasks = [task for task in tasks if task["id"] != id]
    save_tasks()
    return redirect(url_for("tsk.show_tasks"))
