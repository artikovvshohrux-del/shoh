import os
import logging
from instagrapi import Client
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Instagram client
cl = Client()

# Sizning ma'lumotlaringiz
TELEGRAM_TOKEN = "8025164856:AAE3ObgRhiMZiGg_MV7I7N7ifRSL4BgkKSA"
INSTA_LOGIN = "artikovvshohrux"
INSTA_PASSWORD = "Shohruxbek2007"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Botni ishga tushirganda chiqadigan xabar"""
    welcome_text = (
        "👋 Salom! Men Instagram postlarini yuklab beruvchi botman!\n\n"
        "📥 Qanday ishlaydi?\n"
        "1. Instagramdagi post linkini yuboring\n"
        "2. Men videoni yoki rasmini yuklab beraman\n\n"
        "📌 Eslatma: Faqat OMMOVIY (public) postlarni yuklab olaman.\n"
        "🔒 Private accountlarni qo'llab-quvvatlamayman."
    )
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yordam komandasi"""
    help_text = (
        "🆘 Yordam:\n\n"
        "• Instagram post linkini yuboring\n"
        "• Reels ham ishlaydi\n"
        "• Faqat public postlar\n"
        "• Har bir foydalanuvchi uchun 5 ta so'rov/soat\n\n"
        "👨‍💻 Yaratuvchi: @artikovvshohrux"
    )
    await update.message.reply_text(help_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi xabarini qayta ishlash"""
    text = update.message.text.strip()
    
    # Faqat Instagram linklari
    if "instagram.com" in text:
        try:
            await update.message.reply_text("⏳ Post yuklanmoqda... Iltimos, kuting!")
            
            # Linkdan media ID ni olish
            media_pk = cl.media_pk_from_url(text)
            media_info = cl.media_info(media_pk)
            
            # Video yuklash
            if media_info.media_type == 2:  # Video
                video_path = cl.video_download(media_pk)
                await update.message.reply_video(
                    video=open(video_path, 'rb'),
                    caption="✅ Yuklandi! @artikovvshohrux"
                )
                os.remove(video_path)  # Faylni o'chirish
                
            # Rasm yuklash
            elif media_info.media_type == 1:  # Rasm
                photo_path = cl.photo_download(media_pk)
                await update.message.reply_photo(
                    photo=open(photo_path, 'rb'),
                    caption="✅ Yuklandi! @artikovvshohrux"
                )
                os.remove(photo_path)  # Faylni o'chirish
                
            # Carousel (bir nechta rasm/video)
            elif media_info.media_type == 8:  # Album
                album_path = cl.album_download(media_pk)
                for item in album_path:
                    if item.endswith('.mp4'):
                        await update.message.reply_video(video=open(item, 'rb'))
                    else:
                        await update.message.reply_photo(photo=open(item, 'rb'))
                    os.remove(item)
                await update.message.reply_text("✅ Butun albom yuklandi!")
                
            else:
                await update.message.reply_text("❌ Bu turdagi postni qo'llab-quvvatlamayman.")
                
        except Exception as e:
            error_msg = str(e).lower()
            if "challenge" in error_msg or "login" in error_msg:
                await update.message.reply_text(
                    "⚠️ Instagram hisobimda muammo bor. Iltimos, keyinroq qayta urinib ko'ring."
                )
            elif "private" in error_msg:
                await update.message.reply_text(
                    "🔒 Bu post private accountga tegishli. Faqat public postlarni yuklab olaman."
                )
            else:
                await update.message.reply_text(
                    f"❌ Xatolik yuz berdi: {str(e)[:100]}..."
                )
            logger.error(f"Xatolik: {e}")
    else:
        await update.message.reply_text(
            "📎 Iltimos, faqat Instagram post linkini yuboring!\n\n"
            "Misol: https://www.instagram.com/p/ABC123/"
        )

def main():
    """Botni ishga tushirish"""
    try:
        # Instagramga kirish
        cl.login(INSTA_LOGIN, INSTA_PASSWORD)
        logger.info("✅ Instagramga muvaffaqiyatli kirildi!")
    except Exception as e:
        logger.error(f"Instagramga kirishda xatolik: {e}")
        raise
    
    # Botni sozlash
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Handlerlarni qo'shish
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Botni ishga tushirish
    logger.info("🤖 Bot ishga tushdi!")
    application.run_polling()

if __name__ == "__main__":
    main()