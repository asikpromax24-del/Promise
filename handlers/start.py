from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.future import select
from database.db import AsyncSessionLocal
from database.models import User
from handlers.keyboards import get_main_menu

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.telegram_id == message.from_user.id)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            user = User(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                full_name=message.from_user.full_name
            )
            session.add(user)
            await session.commit()

    welcome_text = (
        "স্বাগতম **কথার খাতা** (Promise Keeper)-এ! 🤝\n\n"
        "বট বিচারক নয়, সাক্ষী। এটি আপনার নিজের কাছে বা অন্যদের দেওয়া প্রতিশ্রুতি মনে রাখতে এবং রক্ষা করতে সাহায্য করবে।\n\n"
        "নিচের মেনু থেকে আপনার পছন্দসই অপশন বেছে নিন:"
    )
    await message.answer(welcome_text, reply_markup=get_main_menu(), parse_mode="Markdown")