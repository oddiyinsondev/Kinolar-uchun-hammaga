from aiogram import Router, types, Bot, F
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import admin_id as ADMINS
from base import add_user, get_channels,block_user,unblock_user
from utils import check_subscription
from aiogram.types import ChatMemberUpdated

register = Router()


# Kanallar ro‘yxati keyboard
def build_channels_keyboard(bot: Bot):
    builder = InlineKeyboardBuilder()
    channels = get_channels()  # [(ch_id, ch_link), ...]
    for ch_id, ch_link in channels:
        builder.button(text=f"📢 Kanalga obuna bo‘lish", url=ch_link)
    builder.button(text="✅ Obuna bo‘ldim", callback_data="check_subs")
    builder.adjust(1)
    return builder.as_markup()


@register.message(CommandStart())
async def start_handler(message: types.Message, bot: Bot):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name

    add_user(user_id, username, first_name, last_name)

    # 👑 Admin uchun
    if user_id in ADMINS:
        text = (
            "👑 Salom, admin!\n\n"
            "📋 Sizning buyruqlaringiz:\n"
            "/movies – 🎬 Kinolarni idlarini korish\n"
            "/addmovie – 🎬 Kino qo‘shish\n"
            "/edit_movie – 🖊 Kinoni tahrirlash\n"
            "/remove_movie – 🗑 Kino o‘chirish\n"
            "/addchannel – ➕ Kanal qo‘shish\n"
            "/removechannel – 🗑 Kanal o‘chirish\n"
            "/channels – 📢 Kanallar ro‘yxati\n"
            "/stats – 📊 Statistika\n"
        )

        await message.answer(text)
        return

    # Oddiy user uchun
    channels = get_channels()
    if channels:
        is_subscribed = await check_subscription(bot, user_id, channels)
        if not is_subscribed:
            await message.answer(
                "❌ Botdan foydalanish uchun barcha kanallarga obuna bo‘ling!",
                reply_markup=build_channels_keyboard(bot)
            )
            return

    await message.answer("✅ Xush kelibsiz! Botdan foydalanishingiz mumkin.")


# Callback tugma tekshirish
@register.callback_query(F.data == "check_subs")
async def check_subs_callback(query: types.CallbackQuery, bot: Bot):
    user_id = query.from_user.id
    channels = get_channels()

    unsubscribed = await check_subscription(bot, user_id, channels)

    if not unsubscribed:
        # ✅ Hamma kanalga obuna bo‘lgan
        await query.message.edit_text("✅ Siz barcha kanallarga obuna bo‘ldingiz! Endi botdan foydalanishingiz mumkin.")
    else:
        # ❌ Obuna bo‘lmagan kanallar ro‘yxati
        text = "❌ Siz quyidagi kanallarga obuna bo‘lmadingiz:\n\n"
        builder = InlineKeyboardBuilder()
        for idx, (_, ch_link) in enumerate(unsubscribed, start=1):
            text += f"➡️ Kanal {idx}\n"
            builder.button(text=f"📢 Kanal {idx} ga obuna bo‘lish", url=ch_link)

        builder.button(text="✅ Obuna bo‘ldim", callback_data="check_subs")
        builder.adjust(1)

        await query.message.edit_text(text, reply_markup=builder.as_markup())

    await query.answer()


@register.my_chat_member()
async def track_block(update: ChatMemberUpdated):
    new_status = update.new_chat_member.status
    user = update.from_user

    if new_status == "kicked":   # user botni blokladi
        block_user(user.id)

    elif new_status == "member":  # user qayta yoqdi
        unblock_user(user.id)