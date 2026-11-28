
# ==================================================
# FITFUSION AI - CHAT MANAGER
# ==================================================

try:
    from .database import (
        create_conversation,
        list_conversations,
        get_conversation,
        get_messages,
        save_message,
        rename_conversation,
        set_pinned,
        delete_conversation,
        check_connection,
    )

except ImportError:
    from database import (
        create_conversation,
        list_conversations,
        get_conversation,
        get_messages,
        save_message,
        rename_conversation,
        set_pinned,
        delete_conversation,
        check_connection,
    )


def initialize_chat_manager():
    try:
        check_connection()
        return True

    except Exception as error:
        print(f"Chat manager initialization failed: {error}")
        return False


def create_new_chat(user_id):
    try:
        return create_conversation(user_id)

    except Exception as error:
        print(f"Error creating conversation: {error}")
        return None


def get_chat_history(user_id, search_text=""):
    try:
        return list_conversations(user_id, search_text)

    except Exception as error:
        print(f"Error retrieving chat history: {error}")
        return []


def load_chat(user_id, conversation_id):
    try:
        conversation = get_conversation(user_id, conversation_id)

        if conversation is None:
            return None, []

        messages = get_messages(user_id, conversation_id)

        return conversation, messages

    except Exception as error:
        print(f"Error loading conversation: {error}")
        return None, []


def add_message(
    user_id,
    conversation_id,
    role,
    content,
    sources=None,
):
    try:
        return save_message(
            session_id=user_id,
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources=sources,
        )

    except Exception as error:
        print(f"Error saving message: {error}")
        return False


def update_chat_title(user_id, conversation_id, new_title):
    try:
        return rename_conversation(
            user_id,
            conversation_id,
            new_title,
        )

    except Exception as error:
        print(f"Error renaming conversation: {error}")
        return False


def toggle_pin(user_id, conversation_id, is_pinned):
    try:
        return set_pinned(
            user_id,
            conversation_id,
            is_pinned,
        )

    except Exception as error:
        print(f"Error updating pin status: {error}")
        return False


def remove_chat(user_id, conversation_id):
    try:
        return delete_conversation(
            user_id,
            conversation_id,
        )

    except Exception as error:
        print(f"Error deleting conversation: {error}")
        return False


def search_chat_history(user_id, query):
    try:
        return list_conversations(
            user_id,
            search_text=query,
        )

    except Exception as error:
        print(f"Error searching conversations: {error}")
        return []


def get_chat_statistics(user_id):
    try:
        conversations = list_conversations(user_id)

        total_chats = len(conversations)

        pinned_chats = sum(
            1 for chat in conversations
            if chat.get("is_pinned", False)
        )

        return {
            "total_chats": total_chats,
            "pinned_chats": pinned_chats,
            "unpinned_chats": total_chats - pinned_chats,
        }

    except Exception as error:
        print(f"Error retrieving chat statistics: {error}")

        return {
            "total_chats": 0,
            "pinned_chats": 0,
            "unpinned_chats": 0,
        }
