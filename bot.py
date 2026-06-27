import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import requests

# ضع التوكن الخاص بك هنا بين علامتي الاقتباس
TOKEN = '8803535754:AAH0y_R4EcYpsUJYHPl2H8UiDZx4mS4OiRI'

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك في البوت السحابي المطور للأغاني! 🎵")

async def search_song(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    waiting_msg = await update.message.reply_text("جاري البحث السريع... 🔎")
    try:
        search_url = f"https://apple.com{query}&entity=song&limit=1"
        response = requests.get(search_url).json()
        if response.get('resultCount', 0) > 0:
            track = response['results'][0]
            title = f"{track.get('trackName')} - {track.get('artistName')}"
            thumbnail = track.get('artworkUrl100', '').replace('100x100bb', '600x600bb')
            audio_url = track.get('previewUrl')

            keyboard = [[InlineKeyboardButton("📥 تحميل الأغنية المباشر", callback_data="dl_direct")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            context.user_data['current_audio'] = audio_url
            context.user_data['current_title'] = title
            await waiting_msg.delete()
            await update.message.reply_photo(photo=thumbnail, caption=f"🎵 **تم العثور على:** {title}", reply_markup=reply_markup, parse_mode="Markdown")
        else:
            await waiting_msg.edit_text("لم يتم العثور على الأغنية.")
    except Exception as e:
        await waiting_msg.edit_text("حدث خطأ أثناء البحث.")

async def download_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    audio_url = context.user_data.get('current_audio')
    title = context.user_data.get('current_title', 'Audio')
    if not audio_url:
        await query.message.reply_text("اعد البحث مجدداً.")
        return
    try:
        await query.message.reply_audio(audio=audio_url, filename=f"{title}.mp3", caption="تم التحميل! 🎧")
    except Exception as e:
        await query.message.reply_text("عذراً، فشل التحميل.")

def main():
    threading.Thread(target=run_health_server, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_song))
    app.add_handler(CallbackQueryHandler(download_callback, pattern="^dl_direct"))
    app.run_polling()

if __name__ == '__main__':
    main()
