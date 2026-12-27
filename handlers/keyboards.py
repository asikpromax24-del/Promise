from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ নতুন কথা"), KeyboardButton(text="📋 আমার বোর্ড")],
            [KeyboardButton(text="📅 আজ"), KeyboardButton(text="⚙️ সেটিং")]
        ],
        resize_keyboard=True
    )

def get_new_promise_methods() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✍️ এক লাইনে লিখুন", callback_data="new_method_line")],
        [InlineKeyboardButton(text="📝 ধাপে ধাপে তৈরি করুন", callback_data="new_method_step")],
        [InlineKeyboardButton(text="❌ বাতিল", callback_data="new_cancel")]
    ])

def get_step1_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 নিজেকে", callback_data="step1_self")],
        [InlineKeyboardButton(text="🤝 কাউকে দিয়েছি (Outbound)", callback_data="step1_outbound")],
        [InlineKeyboardButton(text="📥 কেউ আমাকে দিয়েছে (Inbound)", callback_data="step1_inbound")],
        [InlineKeyboardButton(text="❌ বাতিল", callback_data="new_cancel")]
    ])

def get_confirmation_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ সংরক্ষণ করুন", callback_data="confirm_save"), InlineKeyboardButton(text="❌ বাতিল করুন", callback_data="confirm_cancel")]
    ])

def get_promise_action_keyboard(promise_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ রেখেছি", callback_data=f"check_kept_{promise_id}"),
            InlineKeyboardButton(text="⏳ সময় বাড়াব", callback_data=f"check_extend_{promise_id}"),
            InlineKeyboardButton(text="❌ পারিনি", callback_data=f"check_failed_{promise_id}")
        ],
        [
            InlineKeyboardButton(text="🗑️ মুছুন", callback_data=f"promise_delete_{promise_id}"),
            InlineKeyboardButton(text="🔙 বোর্ড", callback_data="board_back")
        ]
    ])

def get_settings_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌐 ভাষা (Language)", callback_data="set_lang")],
        [InlineKeyboardButton(text="🌍 Timezone", callback_data="set_tz")],
        [InlineKeyboardButton(text="🌙 Quiet Hours", callback_data="set_quiet")],
        [InlineKeyboardButton(text="⚡ Intensity", callback_data="set_intensity")],
        [InlineKeyboardButton(text="🏖️ Vacation Mode", callback_data="set_vacation")],
        [InlineKeyboardButton(text="📥 ডেটা Export", callback_data="set_export")],
        [InlineKeyboardButton(text="🗑️ সব ডেটা Delete", callback_data="set_delete_all")],
        [InlineKeyboardButton(text="💡 Feedback", callback_data="set_feedback"), InlineKeyboardButton(text="❓ Help", callback_data="set_help")]
    ])