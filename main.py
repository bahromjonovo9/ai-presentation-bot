import os
import openai
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from pptx import Presentation

# ENV dan tokenlarni olish
BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

openai.api_key = OPENAI_API_KEY

# Foydalanuvchi ma’lumotlari
users = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📌 Prezentatsiya mavzusini kiriting:")
    users[update.effective_user.id] = {}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text

    if "topic" not in users[uid]:
        users[uid]["topic"] = text
        await update.message.reply_text("📄 Necha bet slayd bo‘lsin?")
        return

    if "slides" not in users[uid]:
        if not text.isdigit():
            await update.message.reply_text("❌ Iltimos, faqat raqam kiriting.")
            return

        users[uid]["slides"] = int(text)
        await update.message.reply_text("⏳ Slayd tayyorlanmoqda, kuting...")

        file_path = await create_presentation(
            users[uid]["topic"],
            users[uid]["slides"]
        )

        await update.message.reply_document(document=open(file_path, "rb"))
        users.pop(uid)

async def create_presentation(topic, slides_count):
    prompt = f"""
    {slides_count} betlik professional prezentatsiya yarat.
    Mavzu: {topic}
    Til: o‘zbek tili.
    Har bir slayd uchun:
    - Sarlavha
    - 4–6 ta punkt
    Format:
    SLIDE 1:
    Title:
    Content:
    """

    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.choices[0].message.content

    prs = Presentation()
    for block in text.split("SLIDE")[1:]:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        lines = [l for l in block.split("\n") if l.strip()]

        slide.shapes.title.text = lines[1].replace("Title:", "").strip()
        slide.placeholders[1].text = "\n".join(lines[2:])

    filename = f"{topic}.pptx"
    prs.save(filename)
    return filename

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
