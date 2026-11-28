
import os
from threading import RLock
import re
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import PyMongoError


# --------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "fitfusion_ai")


# --------------------------------------------------
# 2. GLOBAL DATABASE VARIABLES
# --------------------------------------------------

client = None
db = None
_connection_lock = RLock()

users_collection = None
conversations_collection = None
messages_collection = None


# --------------------------------------------------
# 3. CONNECT TO MONGODB
# --------------------------------------------------

def connect_database():
    with _connection_lock:
        return _connect_database()

def _connect_database():
    global client, db
    global users_collection
    global conversations_collection
    global messages_collection

    if not MONGODB_URI:
        print("MONGODB_URI is missing from the .env file.")
        return False

    try:
        # MongoClient pools connections and reconnects automatically.
        if client is not None and users_collection is not None:
            return True

        # Create MongoDB connection
        new_client = MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=20000,
            socketTimeoutMS=20000,
        )

        # Verify connection
        new_client.admin.command("ping")

        client = new_client
        db = client[MONGODB_DATABASE]

        # Initialize collections
        users_collection = db["users"]
        conversations_collection = db["conversations"]
        messages_collection = db["messages"]

        # Create indexes without custom names
        users_collection.create_index(
            [("email", ASCENDING)],
            unique=True
        )

        # Only real Google subject strings participate in this unique index.
        users_collection.create_index(
            [("google_sub", ASCENDING)],
            unique=True,
            partialFilterExpression={"google_sub": {"$type": "string"}},
            name="unique_google_subject"
        )

        conversations_collection.create_index(
            [
                ("session_id", ASCENDING),
                ("is_pinned", DESCENDING),
                ("updated_at", DESCENDING)
            ]
        )

        conversations_collection.create_index([("session_id", ASCENDING), ("conversation_id", ASCENDING)])

        messages_collection.create_index(
            [
                ("session_id", ASCENDING),
                ("conversation_id", ASCENDING),
                ("timestamp", ASCENDING)
            ]
        )

        print("MongoDB connected successfully!")
        return True

    except (PyMongoError, ValueError) as error:

        if client is not None:
            try:
                client.close()
            except Exception:
                pass

        client = None
        db = None
        users_collection = None
        conversations_collection = None
        messages_collection = None

        print(f"MongoDB connection failed: {type(error).__name__}")
        return False


# --------------------------------------------------
# 4. CHECK DATABASE CONNECTION
# --------------------------------------------------

def check_connection():

    if not connect_database():
        raise ConnectionError("MongoDB is not connected.")

    return True


def _require_collections():

    if (
        conversations_collection is None
        or messages_collection is None
    ):
        check_connection()


# --------------------------------------------------
# 5. CREATE NEW CONVERSATION
# --------------------------------------------------

def create_conversation(session_id):

    _require_collections()

    now = datetime.now(timezone.utc)
    conversation_id = str(uuid4())

    conversation_data = {
        "conversation_id": conversation_id,
        "session_id": str(session_id),
        "title": "New conversation",
        "is_pinned": False,
        "created_at": now,
        "updated_at": now,
    }

    conversations_collection.insert_one(conversation_data)

    return conversation_id


# --------------------------------------------------
# 6. LIST CONVERSATIONS
# --------------------------------------------------

def list_conversations(session_id, search_text=""):

    _require_collections()

    query = {
        "session_id": str(session_id)
    }

    search_text = (search_text or "").strip()

    if search_text:
        query["title"] = {
            "$regex": re.escape(search_text),
            "$options": "i"
        }

    conversations = list(
        conversations_collection.find(
            query,
            {"_id": 0}
        ).sort(
            [
                ("is_pinned", DESCENDING),
                ("updated_at", DESCENDING)
            ]
        )
    )

    return conversations


# --------------------------------------------------
# 7. GET SINGLE CONVERSATION
# --------------------------------------------------

def get_conversation(session_id, conversation_id):

    _require_collections()

    conversation = conversations_collection.find_one(
        {
            "session_id": str(session_id),
            "conversation_id": str(conversation_id)
        },
        {"_id": 0}
    )

    return conversation


# --------------------------------------------------
# 8. GET MESSAGES
# --------------------------------------------------

def get_messages(session_id, conversation_id):

    _require_collections()

    # Verify conversation ownership
    conversation = get_conversation(
        session_id,
        conversation_id
    )

    if conversation is None:
        return []

    messages = list(
        messages_collection.find(
            {
                "session_id": str(session_id),
                "conversation_id": str(conversation_id)
            },
            {"_id": 0}
        ).sort(
            "timestamp",
            ASCENDING
        )
    )

    return messages


# --------------------------------------------------
# 9. SAVE MESSAGE
# --------------------------------------------------

def save_message(
    session_id,
    conversation_id,
    role,
    content,
    sources=None
):

    _require_collections()

    if role not in {"user", "assistant"}:
        raise ValueError(
            "role must be 'user' or 'assistant'."
        )

    # Verify conversation ownership
    conversation = get_conversation(
        session_id,
        conversation_id
    )

    if conversation is None:
        raise ValueError(
            "Conversation not found for this session."
        )

    now = datetime.now(timezone.utc)

    message_data = {
        "session_id": str(session_id),
        "conversation_id": str(conversation_id),
        "role": role,
        "content": str(content),
        "sources": sources or [],
        "timestamp": now,
    }

    messages_collection.insert_one(message_data)

    # Update conversation
    update_fields = {
        "updated_at": now
    }

    # Generate title from the first user message
    if (
        role == "user"
        and conversation.get("title") == "New conversation"
    ):

        title = " ".join(str(content).split())[:60]

        if title:
            update_fields["title"] = title

    conversations_collection.update_one(
        {
            "session_id": str(session_id),
            "conversation_id": str(conversation_id)
        },
        {
            "$set": update_fields
        }
    )

    return True


# --------------------------------------------------
# 10. RENAME CONVERSATION
# --------------------------------------------------

def rename_conversation(
    session_id,
    conversation_id,
    new_title
):

    _require_collections()

    new_title = (new_title or "").strip()

    if not new_title:
        return False

    result = conversations_collection.update_one(
        {
            "session_id": str(session_id),
            "conversation_id": str(conversation_id)
        },
        {
            "$set": {
                "title": new_title[:100],
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.matched_count == 1


# --------------------------------------------------
# 11. PIN / UNPIN CONVERSATION
# --------------------------------------------------

def set_pinned(
    session_id,
    conversation_id,
    is_pinned
):

    _require_collections()

    result = conversations_collection.update_one(
        {
            "session_id": str(session_id),
            "conversation_id": str(conversation_id)
        },
        {
            "$set": {
                "is_pinned": bool(is_pinned),
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.matched_count == 1


# --------------------------------------------------
# 12. DELETE CONVERSATION
# --------------------------------------------------

def delete_conversation(
    session_id,
    conversation_id
):

    _require_collections()

    query = {
        "session_id": str(session_id),
        "conversation_id": str(conversation_id)
    }

    result = conversations_collection.delete_one(query)

    if result.deleted_count == 1:
        messages_collection.delete_many(query)
        return True

    return False


# --------------------------------------------------
# 13. CLOSE DATABASE CONNECTION
# --------------------------------------------------

def close_database():

    global client, db
    global users_collection
    global conversations_collection
    global messages_collection

    if client is not None:
        client.close()

    client = None
    db = None

    users_collection = None
    conversations_collection = None
    messages_collection = None

    print("MongoDB connection closed.")
