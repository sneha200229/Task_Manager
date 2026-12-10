from flask import (
    Flask,
    render_template,
    request,
    url_for,
    flash,
    redirect,
    flash,
    session,
)
import json
import os, uuid

DATA_FILE = "data/tasks.json"
data_file1 = "data/users.json"

os.makedirs("data", exist_ok=True)


def load_users():
    try:
        with open(data_file1, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


users = load_users()


def save_users():
    with open(data_file1, "w") as file:
        json.dump(users, file, indent=4)


# temporary function created to give id to existing users.
# def migrate_existing_users():

#     for user in users:
#         if "user_name" not in user:
#             user["user_name"] = session["username"]

#     save_users()

#     print("Existing users updated with UUIDs!")


def load_tasks():
    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_tasks():
    with open(DATA_FILE, "w") as file:  # json to python
        json.dump(tasks, file, indent=4)


tasks = load_tasks()
app = Flask(__name__)
app.secret_key = "my-task-manager-secret"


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


@app.route("/login", methods=["GET", "POST"])
def login():
    username = ""
    if request.method == "POST":
        username = request.form.get("name")  # html to python
        emailAddress = request.form.get("email")

        for user in users:
            if username == user["name"] and emailAddress == user["email"]:
                session["user_id"] = user["id"]
                session["username"] = user["name"]
                return redirect(url_for("home"))
                # the inside variable username must be matching with the left username=session.get("username")
                # can even write session["logged_in_user"]=username  username=session.get("logged_in_user")
        return "Invalid creds"

    return render_template("login.html")  # python to html


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def home():
    username = session.get("username")
    if not username:
        return redirect(url_for("login"))
    current_user_id = session.get("user_id")
    user_tasks = [task for task in tasks if task.get("user_id") == current_user_id]
    return show_data("index.html", user_tasks)


@app.route("/tasks")
def show_tasks():
    username = session.get("username")
    current_loggedin_user = session.get("id")
    if not username:
        return redirect(url_for("login"))
    status = request.args.get("status")
    save_tasks()
    priority = request.args.get("priority")
    if priority and current_loggedin_user:
        filtered_tasks = []
        for task in tasks:
            if task["priority"].lower() == priority.lower():
                filtered_tasks.append(task)
        return show_data("tasks.html", filtered_tasks)
    if status and current_loggedin_user:
        filtered_tasks = []
        for task in tasks:
            if task["status"].lower() == status.lower():
                filtered_tasks.append(task)
        return show_data("tasks.html", filtered_tasks)
    return show_data("tasks.html", tasks)


@app.route("/tasks/<string:id>")
def show_task_byid(id):
    username = session.get("username")
    if not username:
        return redirect(url_for("login"))
    for task in tasks:
        if task["id"] == id:
            return render_template("task_detail.html", task=task)
    return "Task not found", 404


# route to add new task
@app.route("/tasks/add", methods=["GET", "POST"])
def taskadd():
    username = session.get("username")
    if not username:
        return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form.get("title")
        desc = request.form.get("description")
        status = request.form.get("status")
        priority = request.form.get("priority")
        # new_id = max((task["id"] for task in tasks), default=0) + 1
        new_task = {
            "id": str(uuid.uuid4()),
            "user_id": session["user_id"],
            "user_name": session["username"],
            "title": title,
            "description": desc,
            "status": status,
            "priority": priority,
        }
        tasks.append(new_task)
        save_tasks()
        flash("Task added succesffully!")
        return redirect(url_for("show_tasks"))
    return render_template("add_task.html")


@app.route("/tasks/<string:id>/edit", methods=["GET", "POST"])
def editTask(id):
    username = session.get("username")
    if not username:
        return redirect(url_for("login"))
    task = next((t for t in tasks if t["id"] == id), None)
    if task is None:
        return "Task not found", 404
    if request.method == "POST":
        task["description"] = request.form.get("description")
        task["status"] = request.form.get("status")
        task["priority"] = request.form.get("priority")
        save_tasks()
        return redirect(url_for("show_tasks"))
    return render_template("editTask.html", task=task)


@app.route("/tasks/<string:id>/delete", methods=["GET", "POST"])
def deleteTask(id):
    username = session.get("username")
    if not username:
        return redirect(url_for("login"))
    global tasks
    tasks = [task for task in tasks if task["id"] != id]
    save_tasks()
    return redirect(url_for("show_tasks"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        userid = str(uuid.uuid4())  # creates unique user id
        username = request.form.get("name")
        emailAddress = request.form.get("email")
        if not username:
            return "Name is required"
        if not emailAddress:
            return "Email is required"
        new_user = {"id": userid, "name": username, "email": emailAddress}
        users.append(new_user)
        save_users()
        flash("Registration successful!! Now login again", category="message")
        return redirect(url_for("login"))
        # return f"Your name is {username} and email is {emailAddress}"

    return render_template("register.html")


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
    app.run(debug=False, port=5002)
