from flask import (
    Flask,
    render_template,
    request,
    url_for,
    flash,
    redirect,
    flash,
    session,
    Blueprint,
)
import json
import os, uuid
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from storage import load_users, save_users

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    users = load_users()
    if request.method == "POST":
        userid = str(uuid.uuid4())  # creates unique user id
        username = request.form.get("name")
        emailAddress = request.form.get("email")
        password = request.form.get("password")
        re_password = request.form.get("confirm_password")
        if not username:
            return "Name is required"
        if not emailAddress:
            return "Email is required"
        if password != re_password:
            return "incorrect password"
        for user in users:
            if user["email"].lower() == emailAddress.lower():
                flash("Email already registered!")
                return redirect(url_for("auth.register"))
        new_user = {
            "id": userid,
            "name": username,
            "email": emailAddress,
            "password": password,
        }
        users.append(new_user)
        save_users(users)
        flash("Registration successful!! Now login again", category="message")
        return redirect(url_for("auth.login"))
        # return f"Your name is {username} and email is {emailAddress}"

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    username = ""
    if request.method == "POST":
        username = request.form.get("name")  # html to python
        emailAddress = request.form.get("email")
        password = request.form.get("password")
        users = load_users()

        for user in users:
            if emailAddress == user["email"] and password == user["password"]:
                session["user_id"] = user["id"]
                session["username"] = user["name"]
                return redirect(url_for("home"))
                # the inside variable username must be matching with the left username=session.get("username")
                # can even write session["logged_in_user"]=username  username=session.get("logged_in_user")
        flash("Invalid credentials", category="warning")

    return render_template("login.html")  # python to html
