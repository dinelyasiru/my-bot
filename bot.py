from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from datetime import datetime
from PIL import Image, ImageEnhance, ImageFilter
import io

TOKEN ="9280863787:AAHU1Yfwg4QTxgZEkbiFNTx0gHeCAZgwW6U"
ADMIN_ID =1978079060 # <-- Put YOUR Telegram ID here

waiting_birthday = set()
user_style = {}
user_photo_file = {}
approved_18 = set()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username
    name = update.effective_user.first_name

    # INFORM ADMIN WHEN USER STARTS
    try:
        await context.bot.send_message(
            ADMIN_ID,
            f"👤 New user started bot!\nID: {user_id}\nName: {name}\nUsername: @{username}"
        )
    except:
        pass

    keyboard = [
        [InlineKeyboardButton("✅ Yes, I'm 18+", callback_data="yes18")],
        [InlineKeyboardButton("❌ No, I'm under 18", callback_data="no18")],
    ]
    await update.message.reply_text(
        "Welcome to Photo Editing Bot 📸\n\nAre you 18+?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()

    if user_id not in waiting_birthday:
        return

    # MIDDLE WAY: 20023 = 2002 March, 200212 = 2002 December
    if len(text) < 5 or len(text) > 6 or not text.isdigit():
        await update.message.reply_text("Type like this: Year + Month\nExample: 2002 March = 20023")
        return

    year = int(text[:4])
    month = int(text[4:])

    if month < 1 or month > 12:
        await update.message.reply_text("Month must be 1 to 12. Example: 2002 March = 20023")
        return

    if year < 1950 or year > 2026:
        await update.message.reply_text("Enter a real year. Example: 20023")
        return

    now = datetime.now()
    age = now.year - year - ((now.month, now.day) < (month, 1))

    if age >= 0:
        waiting_birthday.remove(user_id)

        await context.bot.send_message(
            ADMIN_ID,
            f"New user:\nID: {user_id}\nBirthday: {text}\nAge: {age}\nStyle: {user_style.get(user_id)}"
        )
        await context.bot.send_photo(
            ADMIN_ID,
            photo=user_photo_file[user_id],
            caption=f"User {user_id} - Birthday: {text} - Style: {user_style.get(user_id)}"
        )

        await update.message.reply_text(f"Editing your photo in {user_style.get(user_id)} style...")

        file = await context.bot.get_file(user_photo_file[user_id])
        photo_bytes = await file.download_as_bytearray()
        img = Image.open(io.BytesIO(photo_bytes)).convert("RGB")

        if user_style.get(user_id) == "Cinematic":
            img = ImageEnhance.Contrast(img).enhance(1.3)
            img = ImageEnhance.Color(img).enhance(1.2)
            img = ImageEnhance.Brightness(img).enhance(0.95)
        else:
            img = ImageEnhance.Color(img).enhance(1.8)
            img = ImageEnhance.Brightness(img).enhance(1.1)
            img = img.filter(ImageFilter.SMOOTH)

        out = io.BytesIO()
        img.save(out, format="JPEG")
        out.seek(0)
        await update.message.reply_photo(photo=out, caption=f"Done! {user_style.get(user_id)} style ✨")

        # RESTART BUTTON AFTER EDIT
        keyboard = [
            [InlineKeyboardButton("🔄 Restart Bot", callback_data="restart")]
        ]
        await update.message.reply_text(
            "Want to edit another photo?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    else:
        waiting_birthday.remove(user_id)
        await update.message.reply_text("Sorry, this bot is 18+ only.")
        await context.bot.send_message(
            ADMIN_ID,
            f"Under 18 tried.\nID: {user_id}\nAge: {age}\nStyle: {user_style.get(user_id)}"
        )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    # RESTART
    if query.data == "restart":
        waiting_birthday.discard(user_id)
        user_style.pop(user_id, None)
        user_photo_file.pop(user_id, None)
        approved_18.discard(user_id)

        keyboard = [
            [InlineKeyboardButton("✅ Yes, I'm 18+", callback_data="yes18")],
            [InlineKeyboardButton("❌ No, I'm under 18", callback_data="no18")],
        ]
        await query.edit_message_text(
            "Welcome back! Photo Editing Bot 📸\n\nAre you 18+?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    if query.data == "yes18":
        approved_18.add(user_id)
        keyboard = [
            [InlineKeyboardButton("🎬 Cinematic", callback_data="style_cinematic")],
            [InlineKeyboardButton("✨ Anime", callback_data="style_anime")],
        ]
        await query.edit_message_text("✅ You're 18+. Choose your style:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif query.data == "no18":
        await query.edit_message_text("Sorry, this bot is 18+ only.")
    elif query.data == "style_cinematic":
        user_style[user_id] = "Cinematic"
        await query.edit_message_text("You chose 🎬 Cinematic\n\nNow send me your photo 📸")
    elif query.data == "style_anime":
        user_style[user_id] = "Anime"
        await query.edit_message_text("You chose ✨ Anime\n\nNow send me your photo 📸")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in approved_18:
        await update.message.reply_text("Please do /start and confirm you're 18+ first.")
        return
    if user_id not in user_style:
        await update.message.reply_text("Please choose Cinematic or Anime first.")
        return

    user_photo_file[user_id] = update.message.photo[-1].file_id
    waiting_birthday.add(user_id)
    await update.message.reply_text(
        "📸 Beautiful photo received! ✨\n\n"
        "Just one last step before your edit 💫\n\n"
        "Enter the 5-digit code we sent you via Telegram."
    )

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
app.run_polling()