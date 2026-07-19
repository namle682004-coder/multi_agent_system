from pymongo import MongoClient
from pymongo.server_api import ServerApi

# ===== THAY <db_password> BẰNG PASSWORD THẬT CỦA BẠN =====
uri = "mongodb+srv://namle:1234@namle.52nsi1k.mongodb.net/?appName=namle"

# Create a new client and connect to the server
client = MongoClient(uri, server_api=ServerApi('1'))

# Send a ping to confirm a successful connection
try:
    client.admin.command('ping')
    print("✅ Pinged your deployment. You successfully connected to MongoDB!")
    
    # Hiển thị databases
    print("\n📊 Databases:")
    for db in client.list_database_names():
        print(f"  - {db}")
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("\n🔧 Kiểm tra lại:")
    print("1. Password đúng chưa? (1234)")
    print("2. IP đã whitelist chưa? (Network Access → 0.0.0.0/0)")
    print("3. User 'namle' đã được tạo chưa?")