import pytest
import datetime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from database.db import Base
from database.models import User, Promise

@pytest.mark.asyncio
async def test_database_models():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    AsyncSessionTest = async_sessionmaker(engine, expire_on_commit=False)
    
    async with AsyncSessionTest() as session:
        user = User(telegram_id=99988877, username="testuser", full_name="Test User")
        session.add(user)
        await session.commit()
        await session.refresh(user)
        
        promise = Promise(
            user_id=user.id,
            promise_type="self",
            title="Test Promise",
            deadline=datetime.datetime.utcnow() + datetime.timedelta(days=1),
            status_str="active"
        )
        session.add(promise)
        await session.commit()
        await session.refresh(promise)
        
        assert promise.id is not None
        assert promise.user_id == user.id
        assert promise.status_str == "active"
    await engine.dispose()