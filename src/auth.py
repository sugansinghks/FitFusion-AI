
# ==================================================
# FITFUSION AI - AUTHENTICATION MANAGER
# ==================================================

from datetime import datetime, timezone
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError,
    HashingError,
)
from pymongo.errors import DuplicateKeyError, PyMongoError

try:
    from . import database
except ImportError:
    import database


password_hasher = PasswordHasher()


def get_users_collection():
    if database.users_collection is None:
        database.check_connection()
    if database.users_collection is None:
        raise ConnectionError("MongoDB users collection is unavailable.")
    return database.users_collection


def register_user(name, email, password):
    name = (name or "").strip()
    email = (email or "").strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."
    if len(name) > 100:
        return False, "Name must be 100 characters or fewer."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    if len(password) > 128:
        return False, "Password is too long."
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        return False, "Please enter a valid email address."

    try:
        users = get_users_collection()
        now = datetime.now(timezone.utc)

        users.insert_one({
            "name": name,
            "email": email,
            "password_hash": password_hasher.hash(password),
            "auth_provider": "email",
            "email_verified": False,
            "google_sub": None,
            "created_at": now,
            "updated_at": now,
        })

        return True, "Registration successful. You can now log in."

    except DuplicateKeyError:
        return False, "An account with this email already exists."
    except (PyMongoError, HashingError, ConnectionError) as error:
        print(f"Registration error: {error}")
        return False, "Registration failed. Please try again."


def login_user(email, password):
    email = (email or "").strip().lower()

    if not email or not password:
        return False, "Email and password are required.", None
    if len(password) > 128:
        return False, "Invalid email or password.", None

    try:
        users = get_users_collection()
        user = users.find_one({"email": email})

        if user is None:
            return False, "Invalid email or password.", None

        stored_hash = user.get("password_hash")

        if not stored_hash:
            return False, "This account uses Google Login. Please continue with Google.", None

        password_hasher.verify(stored_hash, password)

        if password_hasher.check_needs_rehash(stored_hash):
            upgraded_hash = password_hasher.hash(password)
            users.update_one(
                {"_id": user["_id"]},
                {"$set": {
                    "password_hash": upgraded_hash,
                    "updated_at": datetime.now(timezone.utc),
                }},
            )
            user["password_hash"] = upgraded_hash

        return True, "Login successful!", user

    except VerifyMismatchError:
        return False, "Invalid email or password.", None
    except (VerificationError, InvalidHashError):
        return False, "Unable to verify password. Please contact support.", None
    except (PyMongoError, HashingError, ConnectionError) as error:
        print(f"Login error: {error}")
        return False, "Login failed. Please try again.", None


def get_or_create_google_user(google_sub, email, name, email_verified):
    google_sub = str(google_sub or "").strip()
    email = str(email or "").strip().lower()
    name = (name or "Google User").strip()

    if not google_sub or not email:
        return False, "Google account details are missing.", None

    if email_verified is not True:
        return False, "Your Google email is not verified.", None

    try:
        users = get_users_collection()

        user = users.find_one({"google_sub": google_sub})

        if user:
            return True, "Google login successful!", user

        existing_user = users.find_one({"email": email})

        if existing_user:
            return (
                False,
                "An account already exists with this email. Verify your existing password to link Google securely.",
                None,
            )

        now = datetime.now(timezone.utc)

        user_data = {
            "name": name[:100],
            "email": email,
            "google_sub": google_sub,
            "auth_provider": "google",
            "email_verified": True,
            "created_at": now,
            "updated_at": now,
        }

        result = users.insert_one(user_data)
        new_user = users.find_one({"_id": result.inserted_id})

        return True, "Google account created successfully!", new_user

    except DuplicateKeyError:
        try:
            user = get_users_collection().find_one({"google_sub": google_sub})
        except (PyMongoError, ConnectionError):
            return False, "Google login failed. Please try again.", None

        if user:
            return True, "Google login successful!", user

        return False, "This account already exists. Please try again.", None

    except (PyMongoError, ConnectionError) as error:
        print(f"Google login error: {error}")
        return False, "Google login failed. Please try again.", None


def get_user_by_email(email):
    email = (email or "").strip().lower()

    if not email:
        return None

    try:
        return get_users_collection().find_one({"email": email})
    except (PyMongoError, ConnectionError) as error:
        print(f"User lookup error: {error}")
        return None


def get_user_by_id(user_id):
    try:
        from bson import ObjectId

        if not ObjectId.is_valid(str(user_id)):
            return None

        return get_users_collection().find_one({
            "_id": ObjectId(str(user_id))
        })

    except (PyMongoError, ConnectionError) as error:
        print(f"User lookup error: {error}")
        return None


def update_user_name(user_id, new_name):
    new_name = (new_name or "").strip()

    if not new_name:
        return False, "Name cannot be empty."

    if len(new_name) > 100:
        return False, "Name must be 100 characters or fewer."

    try:
        from bson import ObjectId

        if not ObjectId.is_valid(str(user_id)):
            return False, "Invalid user ID."

        result = get_users_collection().update_one(
            {"_id": ObjectId(str(user_id))},
            {"$set": {
                "name": new_name,
                "updated_at": datetime.now(timezone.utc),
            }},
        )

        if result.matched_count:
            return True, "Name updated successfully."

        return False, "User not found."

    except (PyMongoError, ConnectionError) as error:
        print(f"Profile update error: {error}")
        return False, "Profile update failed."


def change_password(user_id, current_password, new_password):
    if not current_password or not new_password:
        return False, "Both passwords are required."

    if len(new_password) < 8:
        return False, "New password must contain at least 8 characters."

    if len(new_password) > 128:
        return False, "Password is too long."

    try:
        from bson import ObjectId

        if not ObjectId.is_valid(str(user_id)):
            return False, "Invalid user ID."

        users = get_users_collection()
        user = users.find_one({"_id": ObjectId(str(user_id))})

        if user is None:
            return False, "User not found."

        stored_hash = user.get("password_hash")

        if not stored_hash:
            return False, "This account uses Google Login and does not have a password."

        password_hasher.verify(stored_hash, current_password)

        users.update_one(
            {"_id": user["_id"]},
            {"$set": {
                "password_hash": password_hasher.hash(new_password),
                "updated_at": datetime.now(timezone.utc),
            }},
        )

        return True, "Password changed successfully."

    except VerifyMismatchError:
        return False, "Current password is incorrect."
    except (VerificationError, InvalidHashError):
        return False, "Unable to verify current password."
    except (PyMongoError, HashingError, ConnectionError) as error:
        print(f"Password change error: {error}")
        return False, "Password change failed. Please try again."


def link_google_account(google_sub, email, email_verified, password):
    """Link a verified Google identity after authenticating the existing account."""
    google_sub = str(google_sub or "").strip()
    email = str(email or "").strip().lower()
    if not google_sub or not email or email_verified is not True:
        return False, "A verified Google identity is required.", None
    success, message, user = login_user(email, password)
    if not success or not user:
        return False, message, None
    try:
        users = get_users_collection()
        owner = users.find_one({"google_sub": google_sub})
        if owner and owner["_id"] != user["_id"]:
            return False, "This Google identity is already linked to another account.", None
        result = users.update_one(
            {"_id": user["_id"], "email": email,
             "password_hash": user["password_hash"],
             "$or": [{"google_sub": None}, {"google_sub": google_sub}]},
            {"$set": {"google_sub": google_sub, "email_verified": True,
                      "updated_at": datetime.now(timezone.utc)}})
        if not result.matched_count:
            return False, "Account details changed or another Google identity is linked.", None
        linked = users.find_one({"_id": user["_id"], "google_sub": google_sub})
        if linked is None:
            return False, "Unable to load linked account. Please try again.", None
        return True, "Google account linked successfully!", linked
    except DuplicateKeyError:
        return False, "This Google identity is already linked.", None
    except (PyMongoError, ConnectionError):
        return False, "Account linking failed. Please try again.", None
