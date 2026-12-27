from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.future import select
import json

from database.db import AsyncSessionLocal
from database.models import User, Promise
from handlers.keyboards import get_settings_keyboard

router = Router()

@router.message(F.text == "⚙️ সেটিং")
async def settings_menu(message: Message):
    await message.answer("⚙️ **সেটিং ও পছন্দসমূহ:**", reply_markup=get_settings_keyboard(), parse_mode="Markdown")

@router.callback_query(F.data == "set_lang")
async def set_language(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.telegram_id == callback.from_user.id)
        res = await session.execute(stmt)
        user = res.scalar_one_or_none()
        if user:
            user.language = "en" if user.language == "bn" else "bn"
            await session.commit()
            await callback.message.edit_text(f"🌐 ভাষা পরিবর্তিত হয়েছে: {user.language.upper()}")
    await callback.answer()

@router.callback_query(F.data == "set_vacation")
async def set_vacation(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.telegram_id == callback.from_user.id)
        res = await session.execute(stmt)
        user = res.scalar_one_or_none()
        if user:
            user.vacation_mode = not user.vacation_mode
            await session.commit()
            status = "সক্রিয় (Active)" if user.vacation_mode else "বন্ধ (Off)"
            await callback.message.edit_text(f"🏖️ Vacation Mode: {status}")
    await callback.answer()

@router.callback_query(F.data == "set_export")
async def set_export(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.telegram_id == callback.from_user.id)
        res = await session.execute(stmt)
        user = res.scalar_one_or_none()
        if user:
            p_stmt = select(Promise).where(Promise.user_id == user.id)
            p_res = await session.execute(p_stmt)
            promises = p_res.scalars().all()
            data = [{"id": p.id, "title": p.title, "deadline": str(p.deadline), "status": p.status_str} for p in promises]
            await callback.message.answer(f"📥 আপনার ডেটা (JSON):\n\n<code>{json.dumps(data, ensure_ascii=False, indent=2)}</code>", parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "set_delete_all")
async def set_delete_all(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.telegram_id == callback.from_user.id)
        res = await session.execute(stmt)
        user = res.scalar_one_or_none()
        if user:
            p_stmt = select(Promise).where(Promise.user_id == user.id)
            p_res = await session.execute(p_stmt)
            promises = p_res.scalars().all()
            for p in promises:
                await session.delete(p)
            await session.commit()
            await callback.message.edit_text("🗑️ আপনার সব প্রতিশ্রুতি সফলভাবে মুছে ফেলা হয়েছে।")
    await callback.answer()

@router.callback_query(F.data == "set_help")
async def set_help(callback: CallbackQuery):
    await callback.message.edit_text("❓ **সাহায্য ও নির্দেশিকা:**\n\nকথার খাতা একটি সাক্ষী বট। এখানে আপনার প্রতিশ্রুতিগুলো লিখে রাখুন। সময়মতো নোটিফিকেশন পাবেন। বট কোনো বিচার করবে না!")
    await callback.answer()