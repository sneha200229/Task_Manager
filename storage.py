import json
import os, uuid

DATA_FILE = "data/tasks.json"
data_file1 = "data/users.json"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs("data", exist_ok=True)


def load_users():
    try:
        with open(data_file1, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


# users = load_users()


def save_users(users):
    with open(data_file1, "w") as file:
        json.dump(users, file, indent=4)


def load_tasks():
    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


tasks = load_tasks()


def save_tasks():
    with open(DATA_FILE, "w") as file:  # json to python
        json.dump(tasks, file, indent=4)
