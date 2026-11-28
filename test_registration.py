from src.database import connect_database
from src.auth import register_user

if connect_database():
    success, message = register_user(
        "Test User",
        "testuser@example.com",
        "TestPassword123"
    )

    print(message)