import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.future import select
from database.db import AsyncSessionLocal
from database.models import Promise, User

scheduler = AsyncIOScheduler()

async def check_reminders(bot):
    async with AsyncSessionLocal() as session:
        now = datetime.datetime.utcnow()
        # Find active promises whose deadline is approaching or passed and not checked in
        stmt = select(Promise).join(User).where(
            Promise.status_str == "active",
            Promise.deadline <= now + datetime.timedelta(hours=1),
            User.vacation_mode == False
        )
        result = await session.execute(stmt)
        promises = result.scalars().all()

        for p in promises:
            try:
                user_stmt = select(User).where(User.id == p.user_id)
                user_res = await session.execute(user_stmt)
                user = user_res.scalar_one_or_none()
                if user:
                    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
                    kb = InlineKeyboardMarkup(inline_keyboard=[
                        [
                            InlineKeyboardButton(text="✅ রেখেছি", callback_data=f"check_kept_{p.id}"),
                            InlineKeyboardButton(text="⏳ সময় বাড়াব", callback_data=f"check_extend_{p.id}"),
                            InlineKeyboardButton(text="❌ পারিনি", callback_data=f"check_failed_{p.id}")
                        ]
                    ])
                    text = f"⏰ **রিমাইন্ডার / চেক-ইন**\n\nআপনার প্রতিশ্রুতির সময়সীমা বা রিমাইন্ডার সময় এসেছে:\n\n📌 **{p.title}**\nকার কাছে/ব্যাবস্থা: {p.person or 'নিজ'}\nনির্ধারিত সময়: {p.deadline.strftime('%d %b %Y, %I:%M %p')}\n\nআপনি কি কথা রাখতে পেরেছেন?"
                    await bot.send_message(user.telegram_id, text, reply_markup=kb, parse_mode="Markdown")
            except Exception as e:
                print(f"Error sending reminder for promise {p.id}: {e}")

def start_reminder_scheduler(bot):
    scheduler.add_job(check_reminders, "interval", minutes=15, args=[bot])
    scheduler.start()