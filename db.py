import os
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client['gita_app_db']

users_collection = db['users']
sessions_collection = db['sessions']

# --- USER OPERATIONS ---
def get_user_by_email(email):
    return users_collection.find_one({"email": email})

def create_user(username, email, password_hash):
    user = {
        "username": username,
        "email": email,
        "password_hash": password_hash,
        "created_at": datetime.now()
    }
    return users_collection.insert_one(user).inserted_id

# --- SESSION OPERATIONS ---
def create_session(user_id, title="New Chat"):
    session = {
        "user_id": ObjectId(user_id),
        "title": title,
        "messages": [],
        "created_at": datetime.now()
    }
    return sessions_collection.insert_one(session).inserted_id

def get_user_sessions(user_id):
    return list(sessions_collection.find({"user_id": ObjectId(user_id)}).sort("created_at", -1))

def get_session_by_id(session_id):
    return sessions_collection.find_one({"_id": ObjectId(session_id)})

def add_message_to_session(session_id, role, content):
    sessions_collection.update_one(
        {"_id": ObjectId(session_id)},
        {"$push": {"messages": {"role": role, "content": content}}}
    )

def update_session_title(session_id, title):
    sessions_collection.update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {"title": title}}
    )

def delete_all_user_sessions(user_id):
    sessions_collection.delete_many({"user_id": ObjectId(user_id)})
