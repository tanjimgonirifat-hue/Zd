import telebot
import pyotp
import requests
import random
import time
import os
import threading
from flask import Flask
from faker import Faker
from concurrent.futures import ThreadPoolExecutor

# --- ⚙️ কনফিগারেশন ---
TOKEN = '8783194900:AAH__MsqIgqwKn_-Pzg2NdxQsIJ1OjvAVY8' 
WEB_APP_URL = "https://script.google.com/macros/s/AKfycbwsevBN0x4ApVe17lnwiIZEpUE9kS6HkNrKMxSZKx10l6J4ng5wpS7FRVyODOQVPS-uJw/exec"
ADMIN_ID = 8061525743 
ADMIN_PASSWORD = "TanJImGonIRifAT2010FD"
BOT_NAME = "𝐓𝐚𝐧𝐣𝐢𝐦 𝐀𝐮𝐭𝐨𝐦𝐚𝐭𝐢𝐨𝐧"

# বটকে ফাস্ট করার জন্য থ্রেড বাড়ানো হয়েছে
bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=50)
app = Flask(__name__)
fake = Faker()
executor = ThreadPoolExecutor(max_workers=30)

user_tasks = {}
admin_session = [] # যারা পাসওয়ার্ড দিয়ে লগইন করেছে

@app.route('/')
def home():
    return f"🚀 {BOT_NAME} System is High Speed Now!"

# ডাটা দ্রুত পাঠানোর জন্য উন্নত ফাংশন
def send_to_sheet(row):
    try:
        response = requests.post(WEB_APP_URL, json={"row": row}, headers={"Content-Type": "application/json"}, timeout=10)
        return response.status_code == 200
    except:
        return False

# --- 🎨 স্টাইলিশ কিবোর্ড মেনু (একদম নিচে থাকবে) ---
def main_menu(user_id):
    markup = telebot.types.ReplyKeyboardMarkup(row_width=3, resize_keyboard=True)
    markup.row(telebot.types.KeyboardButton('🚀 𝐒𝐭𝐚𝐫𝐭 𝐖𝐨𝐫𝐤'))
    markup.row(
        telebot.types.KeyboardButton('👤 𝐌𝐲 𝐏𝐫𝐨𝐟𝐢𝐥𝐞'), 
        telebot.types.KeyboardButton('💸 𝐖𝐢𝐭𝐡𝐝𝐫𝐚𝐰'), 
        telebot.types.KeyboardButton('👥 𝐌𝐲 𝐑𝐞𝐟𝐞𝐫𝐫𝐚𝐥𝐬')
    )
    markup.row(telebot.types.KeyboardButton('🏆 𝐓𝐨𝐩 𝐖𝐨𝐫𝐤𝐞𝐫𝐬'), telebot.types.KeyboardButton('📞 𝐒𝐮𝐩𝐩𝐨𝐫𝐭'))
    markup.row(telebot.types.KeyboardButton('🌍 𝐋𝐚𝐧𝐠𝐮𝐚𝐠𝐞'))
    
    # অ্যাডমিন প্যানেল বাটন
    if user_id == ADMIN_ID:
        markup.row(telebot.types.KeyboardButton('🔐 𝐀𝐝𝐦𝐢𝐧 𝐏𝐚𝐧𝐞𝐥'))
    return markup

@bot.message_handler(commands=['start'])
def welcome(message):
    bot.send_message(message.chat.id, f"🌟 **𝐖𝐞𝐥𝐜𝐨𝐦𝐞 𝐭𝐨 {BOT_NAME}** 🌟\n━━━━━━━━━━━━━━━━━━\nনিচের মেনু থেকে আপনার কাজ বেছে নিন।", reply_markup=main_menu(message.from_user.id), parse_mode="Markdown")

# --- 🔐 অ্যাডমিন প্যানেল ও পাসওয়ার্ড সিস্টেম ---
@bot.message_handler(func=lambda message: message.text == "🔐 𝐀𝐝𝐦𝐢𝐧 𝐏𝐚𝐧𝐞𝐥")
def admin_login(message):
    if message.from_user.id != ADMIN_ID:
        bot.send_message(message.chat.id, "❌ আপনি এই প্যানেল ব্যবহারের অনুমতিপ্রাপ্ত নন।")
        return
    msg = bot.send_message(message.chat.id, "🔑 **অ্যাডমিন পাসওয়ার্ড দিন:**")
    bot.register_next_step_handler(msg, check_admin_pass)

def check_admin_pass(message):
    if message.text == ADMIN_PASSWORD:
        admin_session.append(message.from_user.id)
        bot.send_message(message.chat.id, "✅ **লগইন সফল!** অ্যাডমিন ড্যাশবোর্ড সক্রিয়।\n\nআপনি এখন গুগল শিট চেক করতে পারেন এবং 'Approved' লিখে ইউজারকে পেমেন্ট নোটিফিকেশন পাঠাতে পারেন।")
    else:
        bot.send_message(message.chat.id, "❌ **ভুল পাসওয়ার্ড!** আবার চেষ্টা করুন।")

# --- 🚀 সুপার ফাস্ট কাজ ও ডাটা সেভিং লজিক ---
@bot.message_handler(func=lambda message: message.text == "🚀 𝐒𝐭𝐚𝐫𝐭 𝐖𝐨𝐫𝐤")
def start_task(message):
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(telebot.types.InlineKeyboardButton("📱 𝐈𝐧𝐬𝐭𝐚𝐠𝐫𝐚𝐦 + 𝟐𝐅𝐀 ⇛ $𝟎.𝟎𝟏𝟕𝟎", callback_data="task_inst"))
    bot.send_message(message.chat.id, "✨ **টাস্ক সিলেক্ট করুন:**", reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data == "task_inst")
def inst_assign(call):
    chat_id = call.message.chat.id
    f_name = f"{fake.first_name()} {fake.last_name()}"
    login = f"{fake.user_name()}{random.randint(10, 99)}"
    pwd = fake.password(length=10)
    
    user_tasks[chat_id] = {"name": f_name, "login": login, "pass": pwd, "start_time": time.time()}
    
    info = (f"📝 **𝐍𝐞𝐰 𝐓𝐚𝐬𝐤**\n━━━━━━━━━\n👤 **Name:** `{f_name}`\n📧 **Login:** `{login}`\n🔑 **Pass:** `{pwd}`\n━━━━━━━━━\n⏳ ৪ মিনিটের মধ্যে **2FA Key** দিন।")
    bot.send_message(chat_id, info, parse_mode="Markdown")
    bot.register_next_step_handler(call.message, get_otp)

def get_otp(message):
    chat_id = message.chat.id
    if not message.text or message.text.startswith('/'): return
    
    # টাইম চেক
    if chat_id in user_tasks and (time.time() - user_tasks[chat_id]['start_time'] > 240):
        bot.send_message(chat_id, "⏰ সময় শেষ! টাস্কটি বাতিল করা হয়েছে।")
        user_tasks.pop(chat_id, None)
        return

    try:
        key = message.text.replace(" ", "")
        totp = pyotp.TOTP(key)
        otp = totp.now()
        user_tasks[chat_id]['2fa_key'] = key
        
        markup = telebot.types.InlineKeyboardMarkup()
        markup.add(telebot.types.InlineKeyboardButton("📤 𝐒𝐮𝐛𝐦𝐢𝐭 𝐑𝐞𝐩𝐨𝐫𝐭", callback_data="final_submit"))
        bot.send_message(chat_id, f"🔢 **OTP:** `{otp}`\n\nসব ঠিক থাকলে সাবমিট করুন।", reply_markup=markup, parse_mode="Markdown")
    except:
        bot.send_message(chat_id, "❌ ভুল কী! আবার দিন।")
        bot.register_next_step_handler(message, get_otp)

@bot.callback_query_handler(func=lambda call: call.data == "final_submit")
def final_save(call):
    chat_id = call.message.chat.id
    data = user_tasks.get(chat_id)
    if data:
        row = [time.ctime(), str(chat_id), data['name'], data['login'], data['pass'], data.get('2fa_key', 'N/A'), "Pending"]
        # Background-এ ডাটা পাঠানো যাতে বট স্লো না হয়
        executor.submit(send_to_sheet, row)
        bot.edit_message_text("✅ **সফলভাবে সাবমিট হয়েছে!** শিটে ডাটা সেভ হচ্ছে।", chat_id, call.message.message_id)
        user_tasks.pop(chat_id, None)

# --- অন্যান্য বাটন ---
@bot.message_handler(func=lambda message: True)
def other_menus(message):
    if message.text == "🏆 𝐓𝐨𝐩 𝐖𝐨𝐫𝐤𝐞𝐫𝐬":
        bot.send_message(message.chat.id, "🏆 **Top 3 Submitters:**\n1. User#827... - 150 IDs\n2. User#912... - 120 IDs")
    elif message.text == "📞 𝐒𝐮𝐩𝐩𝐨𝐫𝐭":
        bot.send_message(message.chat.id, "📞 **Support Admin:** @Tanjim_Admin")
    elif message.text == "💸 𝐖𝐢𝐭𝐡𝐝𝐫𝐚𝐰":
        bot.send_message(message.chat.id, "💰 ব্যালেন্স $0.50 হলে উইথড্র করতে পারবেন।")

def run_web():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))

if __name__ == '__main__':
    threading.Thread(target=run_web).start()
    bot.infinity_polling()

