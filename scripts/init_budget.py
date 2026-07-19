import asyncio
from src.infrastructure.database.mongodb import MongoDBDatabase
from datetime import datetime

async def init_budget():
    db = MongoDBDatabase()
    await db.connect()
    
    # Check if budget exists
    existing = await db.find_one("budgets", {"user_id": "user_123"})
    if existing:
        print(f"✅ Budget already exists for user_123: {existing}")
        return
    
    # Create budget
    budget = {
        "user_id": "user_123",
        "total": 100.0,
        "used": 0.0,
        "remaining": 100.0,
        "currency": "USD",
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    result = await db.insert_one("budgets", budget)
    print(f"✅ Budget created for user_123: ${budget['total']}")
    
    # Verify
    result = await db.find_one("budgets", {"user_id": "user_123"})
    print(f"📊 Budget: {result}")
    
    await db.disconnect()

asyncio.run(init_budget())
