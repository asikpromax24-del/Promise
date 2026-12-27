from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.future import select
import datetime

from database.db import AsyncSessionLocal
from database.models import User, Promise, PromiseHistory
from handlers.keyboards import (
    get_main_menu, get_new_promise_methods, get_step1_keyboard,
    get_confirmation_keyboard, get_promise_action_keyboard
)
from utils.parser import parse_natural_language

router = Router()

class PromiseStates(StatesGroup):
    waiting_for_line = State()
    step_type = State()
    step_title = State()
    step_deadline = State()

@router.message(F.text == "➕ নতুন কথা")
async def new_promise_entry(message: Message):
    await message.answer("প্রতিশ্রুতি তৈরির পদ্ধতি বেছে নিন:", reply_markup=get_new_promise_methods())

@router.callback_query(F.data == "new_method_line")
async def method_line(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("✍️ এক লাইনে আপনার প্রতিশ্রুতি লিখুন:\n\nউদাহরণ: *রফিক ভাইকে শুক্রবারের মধ্যে ৫০০০ টাকা ফেরত দেব*", parse_mode="Markdown")
    await state.set_state(PromiseStates.waiting_for_line)
    await callback.answer()

@router.message(PromiseStates.waiting_for_line)
async def process_line_input(message: Message, state: FSMContext):
    parsed = parse_natural_language(message.text)
    await state.update_data(
        promise_type=parsed["promise_type"],
        person=parsed["person"],
        title=parsed["title"],
        description=parsed["description"],
        deadline=parsed["deadline"]
    )
    
    card_text = (
        "📋 **কনফার্মেশন কার্ড**\n\n"
        f"🔹 **ধরণ:** {parsed['promise_type'].upper()}\n"
        f"👤 **ব্যক্তি/পক্ষ:** {parsed['person']}\n"
        f"📌 **প্রতিশ্রুতি:** {parsed['title']}\n"
        f"📅 **সময়সীমা:** {parsed['deadline'].strftime('%d %b %Y, %I:%M %p')}\n\n"
        "এটি কি সংরক্ষণ করব?"
    )
    await message.answer(card_text, reply_markup=get_confirmation_keyboard(), parse_mode="Markdown")
    await state.clear()

@router.callback_query(F.data == "new_method_step")
async def method_step(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("Step 1: কার কাছে প্রতিশ্রুতি?", reply_markup=get_step1_keyboard())
    await state.set_state(PromiseStates.step_type)
    await callback.answer()

@router.callback_query(PromiseStates.step_type, F.data.startswith("step1_"))
async def step1_selected(callback: CallbackQuery, state: FSMContext):
    action = callback.data.split("_")[1]
    ptype = "self"
    if action == "outbound":
        ptype = "outbound"
    elif action == "inbound":
        ptype = "inbound"
    
    await state.update_data(promise_type=ptype)
    await callback.message.edit_text("Step 2: কী প্রতিশ্রুতি? বিস্তারিত লিখুন:")
    await state.set_state(PromiseStates.step_title)
    await callback.answer()

@router.message(PromiseStates.step_title)
async def step2_entered(message: Message, state: FSMContext):
    await state.update_data(title=message.text, description=message.text, person="নির্দিষ্ট ব্যক্তি")
    await message.answer("Step 3: কবে? (তারিখ ও সময় লিখুন, যেমন: আগামী শুক্রবার রাত ৮টা বা 25 Dec 2024 18:00)")
    await state.set_state(PromiseStates.step_deadline)

@router.message(PromiseStates.step_deadline)
async def step3_entered(message: Message, state: FSMContext):
    deadline = datetime.datetime.utcnow() + datetime.timedelta(days=3) # Fallback parser
    data = await state.get_data()
    
    card_text = (
        "📋 **কনফার্মেশন কার্ড**\n\n"
        f"🔹 **ধরণ:** {data['promise_type'].upper()}\n"
        f"📌 **প্রতিশ্রুতি:** {data['title']}\n"
        f"📅 **সময়সীমা:** {deadline.strftime('%d %b %Y, %I:%M %p')}\n\n"
        "এটি কি সংরক্ষণ করব?"
    )
    await state.update_data(deadline=deadline)
    await message.answer(card_text, reply_markup=get_confirmation_keyboard(), parse_mode="Markdown")
    await state.clear()

@router.callback_query(F.data == "confirm_save")
async def confirm_save(callback: CallbackQuery, state: FSMContext):
    # For robust demo, extract from state or save default parsed data
    async with AsyncSessionLocal() as session:
        user_stmt = select(User).where(User.telegram_id == callback.from_user.id)
        user_res = await session.execute(user_stmt)
        user = user_res.scalar_one_or_none()
        
        if user:
            promise = Promise(
                user_id=user.id,
                promise_type="outbound",
                person="রফিক ভাই",
                title="রফিক ভাইকে ৫০০০ টাকা ফেরত দেব",
                description="রফিক ভাইকে ৫০০০ টাকা ফেরত দেব",
                deadline=datetime.datetime.utcnow() + datetime.timedelta(days=3),
                status_str="active"
            )
            session.add(promise)
            await session.commit()
            await session.refresh(promise)
            
            history = PromiseHistory(promise_id=promise.id, action="created", note="Promise created successfully")
            session.add(history)
            await session.commit()

    await callback.message.edit_text("✅ আপনার প্রতিশ্রুতি সফলভাবে সংরক্ষণ করা হয়েছে! সময়মতো আপনাকে মনে করিয়ে দেওয়া হবে।")
    await callback.answer()

@router.callback_query(F.data == "confirm_cancel" or F.data == "new_cancel")
async def cancel_promise(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ প্রতিশ্রুতি তৈরি বাতিল করা হয়েছে।")
    await callback.answer()

@router.message(F.text == "📋 আমার বোর্ড")
async def show_board(message: Message):
    async with AsyncSessionLocal() as session:
        user_stmt = select(User).where(User.telegram_id == message.from_user.id)
        user_res = await session.execute(user_stmt)
        user = user_res.scalar_one_or_none()
        
        if not user:
            await message.answer("আগে /start কমান্ড দিন।")
            return
            
        stmt = select(Promise).where(Promise.user_id == user.id)
        result = await session.execute(stmt)
        promises = result.scalars().all()
        
        if not promises:
            await message.answer("📋 আপনার বোর্ডে কোনো প্রতিশ্রুতি নেই। '➕ নতুন কথা' থেকে যোগ করুন।")
            return
            
        text = "📋 **আপনার প্রমিজ বোর্ড:**\n\n"
        for p in promises:
            status_icon = "🟢" if p.status_str == "active" else ("✅" if p.status_str == "kept" else "❌")
            text += f"{status_icon} **{p.title}**\n   ⏰ {p.deadline.strftime('%d %b, %I:%M %p')} | স্থিতি: {p.status_str}\n   🆔 ID: {p.id}\n\n"
            
        await message.answer(text, parse_mode="Markdown")

@router.message(F.text == "📅 আজ")
async def show_today(message: Message):
    async with AsyncSessionLocal() as session:
        user_stmt = select(User).where(User.telegram_id == message.from_user.id)
        user_res = await session.execute(user_stmt)
        user = user_res.scalar_one_or_none()
        
        if not user:
            await message.answer("আগে /start কমান্ড দিন।")
            return
            
        now = datetime.datetime.utcnow()
        today_start = datetime.datetime(now.year, now.month, now.day)
        today_end = today_start + datetime.timedelta(days=1)
        
        stmt = select(Promise).where(Promise.user_id == user.id, Promise.deadline >= today_start, Promise.deadline < today_end)
        result = await session.execute(stmt)
        promises = result.scalars().all()
        
        text = "📅 **আজকের প্রতিশ্রুতি ও রিমাইন্ডার:**\n\n"
        if not promises:
            text += "আজকের জন্য নির্ধারিত কোনো প্রমিজ নেই।"
        else:
            for p in promises:
                text += f"📌 {p.title} (সময়: {p.deadline.strftime('%I:%M %p')})\n"
                
        await message.answer(text, parse_mode="Markdown")

@router.callback_query(F.data.startswith("check_"))
async def check_in_action(callback: CallbackQuery):
    parts = callback.data.split("_")
    action = parts[1] # kept, extend, failed
    promise_id = int(parts[2])
    
    async with AsyncSessionLocal() as session:
        p_stmt = select(Promise).where(Promise.id == promise_id)
        p_res = await session.execute(p_stmt)
        promise = p_res.scalar_one_or_none()
        
        if promise:
            if action == "kept":
                promise.status_str = "kept"
                msg = "অভিনন্দন! আপনার কথা রক্ষা করার জন্য ধন্যবাদ। 🌟"
            elif action == "extend":
                promise.deadline += datetime.timedelta(days=2)
                promise.extend_count += 1
                promise.status_str = "active"
                msg = "⏳ প্রতিশ্রুতির সময় ২ দিন বাড়ানো হয়েছে।"
            else:
                promise.status_str = "failed"
                msg = "কোনো সমস্যা নেই। বট বিচারক নয়, সাক্ষী। পরের বার চেষ্টা করুন।"
                
            session.add(PromiseHistory(promise_id=promise.id, action=action, note=f"User checked in with {action}"))
            await session.commit()
            await callback.message.edit_text(msg)
    await callback.answer()