import bcrypt
from db import get_user_by_email, create_user

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

def register_user(username, email, password):
    if get_user_by_email(email):
        return False, "Email already registered"
    
    hashed = hash_password(password)
    user_id = create_user(username, email, hashed)
    return True, user_id

def authenticate_user(email, password):
    user = get_user_by_email(email)
    if user and check_password(password, user['password_hash']):
        return True, user
    return False, "Invalid email or password"
