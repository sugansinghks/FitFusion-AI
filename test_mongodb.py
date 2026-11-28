from src.database import connect_database

result = connect_database()

if result:
    print("FitFusion AI MongoDB connection successful!")
else:
    print("MongoDB connection failed!")