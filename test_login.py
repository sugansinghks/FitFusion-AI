
from src.database import connect_database
from src.auth import login_user

if connect_database():

    success, message, user = login_user(
        "testuser@example.com",
        "TestPassword123"
    )

    print(message)

    if success:
        print("Logged in user:", user["name"])
