from aiogram import Router, F,Bot
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from config import admin_id as ADMINS
from base import add_movie, get_channels, add_channel, remove_channel, get_stats,update_movie,remove_movie,get_movie,get_all_movies,get_all_users
from aiogram.utils.keyboard import InlineKeyboardBuilder
admin_router = Router()

# ================= Kino qo‘shish FSM ================= #
class AddMovie(StatesGroup):
    title = State()
    description = State()
    language = State()
    image = State()
    file = State()


@admin_router.message(Command("addmovie"))
async def cmd_add_movie(message: Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    await message.answer("🎬 Yangi kino qo‘shish\n\n➡️ Kino nomini yuboring:")
    await state.set_state(AddMovie.title)


@admin_router.message(AddMovie.title)
async def add_movie_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("📝 Kino tavsifini yuboring:")
    await state.set_state(AddMovie.description)


@admin_router.message(AddMovie.description)
async def add_movie_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("🌐 Kino tilini yuboring (masalan: Uzbek, English, Russian):")
    await state.set_state(AddMovie.language)


@admin_router.message(AddMovie.language)
async def add_movie_language(message: Message, state: FSMContext):
    await state.update_data(language=message.text)
    await message.answer("🖼 Kino uchun rasm yuboring:")
    await state.set_state(AddMovie.image)


@admin_router.message(AddMovie.image, F.photo)
async def add_movie_image(message: Message, state: FSMContext):
    await state.update_data(image=message.photo[-1].file_id)
    await message.answer("📂 Endi kino faylini yuboring (video yoki document):")
    await state.set_state(AddMovie.file)


@admin_router.message(AddMovie.file, F.document | F.video)
async def add_movie_file(message: Message, state: FSMContext):
    file_id = message.document.file_id if message.document else message.video.file_id
    await state.update_data(file=file_id)

    data = await state.get_data()
    add_movie(
        title=data["title"],
        description=data["description"],
        language=data["language"],
        image=data["image"],
        file=data["file"]
    )

    await message.answer(
        f"✅ Kino muvaffaqiyatli qo‘shildi!\n\n"
        f"🎬 {data['title']}\n"
        f"📝 {data['description']}\n"
        f"🌐 {data['language']}"
    )
    await state.clear()

from aiogram import Router, types, F
from aiogram.filters import Command





# ==================== REMOVE MOVIE ==================== #
class RemoveMovie(StatesGroup):
    waiting_for_id = State()

# ================= START REMOVE MOVIE ================= #
@admin_router.message(Command("remove_movie"))
async def cmd_remove_movie(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    await message.answer("🗑 Iltimos, o‘chirish uchun kino ID’sini yuboring:")
    await state.set_state(RemoveMovie.waiting_for_id)


# ================= RECEIVE MOVIE ID ================= #
@admin_router.message(RemoveMovie.waiting_for_id)
async def receive_movie_id(message: types.Message, state: FSMContext):
    try:
        movie_id = int(message.text)
    except ValueError:
        return await message.answer("❌ Iltimos, faqat raqam yuboring!")

    if remove_movie(movie_id):
        await message.answer(f"✅ Kino ID {movie_id} muvaffaqiyatli o‘chirildi!")
    else:
        await message.answer("❌ Bunday kino topilmadi!")

    await state.clear()


# ================= FSM STATE ================= #
class EditMovie(StatesGroup):
    waiting_for_id = State()
    title = State()
    description = State()
    language = State()
    image = State()
    file = State()

# ================= START EDIT COMMAND ================= #
@admin_router.message(Command("edit_movie"))
async def cmd_edit_movie(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    await message.answer("✏️ Iltimos, tahrirlash uchun kino ID’sini yuboring:")
    await state.set_state(EditMovie.waiting_for_id)

# ================= RECEIVE MOVIE ID ================= #
@admin_router.message(EditMovie.waiting_for_id)
async def receive_movie_id(message: types.Message, state: FSMContext):
    try:
        movie_id = int(message.text)
    except ValueError:
        return await message.answer("❌ Iltimos, faqat raqam yuboring!")

    movie = get_movie(movie_id)
    if not movie:
        return await message.answer("❌ Bunday kino topilmadi!")

    await state.update_data(movie_id=movie_id)
    await message.answer(
        f"🎬 Nom: {movie[1]}\n"
        f"📝 Tavsif: {movie[2]}\n"
        f"🌍 Til: {movie[3]}\n\n"
        "Yangi nomni yuboring (avvalgi nom ko‘rsatilgan):"
    )
    await state.set_state(EditMovie.title)

# ================= EDIT TITLE ================= #
@admin_router.message(EditMovie.title)
async def edit_movie_title(message: types.Message, state: FSMContext):
    if message.text != "/skip":
        await state.update_data(title=message.text)

    await message.answer("📝 Yangi tavsifni yuboring  :")
    await state.set_state(EditMovie.description)


# ================= EDIT DESCRIPTION ================= #
@admin_router.message(EditMovie.description)
async def edit_movie_description(message: types.Message, state: FSMContext):
    if message.text != "":
        await state.update_data(description=message.text)

    await message.answer("🌐 Yangi tilni yuboring (masalan: Uzbek, English, Russian):")
    await state.set_state(EditMovie.language)


# ================= EDIT LANGUAGE ================= #
@admin_router.message(EditMovie.language)
async def edit_movie_language(message: types.Message, state: FSMContext):
    if message.text != "/skip":
        await state.update_data(language=message.text)

    await message.answer("🖼 Yangi rasm yuboring yoki :")
    await state.set_state(EditMovie.image)


# ================= EDIT IMAGE ================= #
@admin_router.message(EditMovie.image, F.photo)
async def edit_movie_image(message: types.Message, state: FSMContext):
    await state.update_data(image=message.photo[-1].file_id)
    await message.answer("📂 Yangi fayl yuboring (video yoki document):")
    await state.set_state(EditMovie.file)


@admin_router.message(EditMovie.image, F.text == "/skip")
async def skip_image(message: types.Message, state: FSMContext):
    # hech narsa yozmaymiz → eski rasm qoladi
    await message.answer("📂 Rasm o‘zgartirilmadi. Endi fayl yuboring :")
    await state.set_state(EditMovie.file)


# ================= EDIT FILE ================= #
@admin_router.message(EditMovie.file, F.document | F.video)
async def edit_movie_file(message: types.Message, state: FSMContext):
    file_id = message.document.file_id if message.document else message.video.file_id
    await state.update_data(file=file_id)

    data = await state.get_data()
    movie = get_movie(data["movie_id"])  # eski kino ma’lumotlari

    update_movie(
        movie_id=data["movie_id"],
        title=data.get("title", movie[1]),
        description=data.get("description", movie[2]),
        language=data.get("language", movie[3]),
        image=data.get("image", movie[4]),
        file=data.get("file", movie[5])
    )
    await message.answer("✅ Kino muvaffaqiyatli tahrirlandi!")
    await state.clear()


@admin_router.message(EditMovie.file, F.text == "/skip")
async def skip_file(message: types.Message, state: FSMContext):
    data = await state.get_data()
    movie = get_movie(data["movie_id"])

    update_movie(
        movie_id=data["movie_id"],
        title=data.get("title", movie[1]),
        description=data.get("description", movie[2]),
        language=data.get("language", movie[3]),
        image=data.get("image", movie[4]),
        file=data.get("file", movie[5])
    )
    await message.answer("✅ Kino muvaffaqiyatli tahrirlandi (eski fayl saqlanib qoldi)!")
    await state.clear()


# ================= Kanal qo‘shish FSM ================= #
class AddChannel(StatesGroup):
    channel_id = State()
    channel_link = State()


@admin_router.message(Command("addchannel"))
async def cmd_add_channel(message: Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    
    await message.answer("📢 Yangi kanal qo‘shish\n\n➡️ Avval kanal ID yuboring (masalan: `-1001234567890`):")
    await state.set_state(AddChannel.channel_id)


@admin_router.message(AddChannel.channel_id)
async def add_channel_id(message: Message, state: FSMContext):
    await state.update_data(channel_id=message.text.strip())
    await message.answer("🔗 Endi kanal linkini yuboring (masalan: `https://t.me/kanal_nomi`):")
    await state.set_state(AddChannel.channel_link)


@admin_router.message(AddChannel.channel_link)
async def add_channel_link(message: Message, state: FSMContext):
    data = await state.get_data()
    channel_id = data["channel_id"]
    channel_link = message.text.strip()

    add_channel(channel_id, channel_link)

    await message.answer(f"✅ Kanal qo‘shildi!\n\n📢 ID: `{channel_id}`\n🔗 Link: {channel_link}")
    await state.clear()


# ================= Kanallarni boshqarish ================= #
@admin_router.message(Command("removechannel"))
async def cmd_remove_channel(message: Message):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    channels = get_channels()
    if not channels:
        return await message.answer("📭 Hozircha hech qanday kanal qo‘shilmagan.")

    builder = InlineKeyboardBuilder()
    text = "🗑 O‘chirish uchun kanalni tanlang:\n\n"
    for idx, (ch_id, ch_link) in enumerate(channels, start=1):
        text += f"{idx}. {ch_link}\n"
        builder.button(text=f"🗑 Kanal {idx}", callback_data=f"remove_ch:{ch_id}")

    builder.adjust(1)
    await message.answer(text, reply_markup=builder.as_markup())

# 📌 Callback orqali o‘chirish
@admin_router.callback_query(F.data.startswith("remove_ch:"))
async def confirm_remove_channel(query: types.CallbackQuery):
    if query.from_user.id not in ADMINS:
        return await query.answer("⛔ Siz admin emassiz!", show_alert=True)

    ch_id = query.data.split(":", 1)[1]
    remove_channel(ch_id)
    await query.message.edit_text(f"🗑 Kanal muvaffaqiyatli o‘chirildi!\n\nID: {ch_id}")
    await query.answer("Kanal o‘chirildi ✅")


@admin_router.message(Command("channels"))
async def cmd_channels(message: Message):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    channels = get_channels()
    if not channels:
        return await message.answer("❌ Hozircha kanal qo‘shilmagan!")

    text = "📢 Majburiy kanallar:\n\n"
    for i, ch in enumerate(channels, 1):
        text += f"{i}. ID: {ch[0]} | 🔗 {ch[1]}\n"

    await message.answer(text)


# ================= Statistikalar ================= #
@admin_router.message(Command("stats"))
async def cmd_stats(message: Message):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    stats = get_stats()
   
    await message.answer(
        f"📊 Statistika:\n\n"
        f"👤 Foydalanuvchilar: {stats['total_users']}\n"
        f"⛔ Bloklangan: {stats['blocked_users']}\n"
        f"🎬 Kinolar: {stats['total_movies']}\n\n"
        
        f"📢 Kanallar: {len(get_channels())}"
    )


# blokc
@admin_router.message(Command("movies"))
async def movie(message:Message):

    movies = get_all_movies()  # bu funksiya barcha kinolarni qaytaradi [(id, title), ...]

    movies_list = "\n".join([f"🎬 {m[1]} (ID: {m[0]})" for m in movies]) if movies else "❌ Kino topilmadi"

    await message.answer(
        f"{movies_list}\n\n"

    )


