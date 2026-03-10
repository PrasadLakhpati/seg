import bcrypt
from core.mongo import get_db

db = get_db()
users = db.users

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())

def create_user(username, password, role):
    users.insert_one({
        "username": username,
        "password": hash_password(password),
        "role": role
    })

def login_user(username, password):
    user = users.find_one({"username": username})
    if user and bcrypt.checkpw(password.encode(), user["password"]):
        return user
    return None