import telebot
import requests
import time
import threading

BOT_TOKEN = "7394250453:AAHFCRM19hSRIYrVKAr93R0dSTqBYxuhK2I"
ALLOWED_GROUP_ID = -1002550583295
like_request_tracker = {}

VIP_USERS = {6710024903}

bot = telebot.TeleBot(BOT_TOKEN)

def call_api(region, uid):
    url = f"https://oneapi-phi.vercel.app/like?uid={uid}&server_name={region}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200 or not response.text.strip():
            return "API_ERROR"
        return response.json()
    except (requests.exceptions.RequestException, requests.exceptions.JSONDecodeError):
        return "API_ERROR"

def process_like(message, region, uid):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if user_id not in VIP_USERS and like_request_tracker.get(user_id, False):
        bot.reply_to(message, "⚠️ You have exceeded your daily request limit! ⏳ Try again later.")
        return

    processing_msg = bot.reply_to(message, "⏳ Processing your request... 🔄")

    time.sleep(1)
    bot.edit_message_text("🔄 Fetching data from server... 10%", chat_id, processing_msg.message_id)
    time.sleep(1)
    bot.edit_message_text("🔄 Validating UID & Region... 30%", chat_id, processing_msg.message_id)
    time.sleep(1)
    bot.edit_message_text("🔄 Sending like request... 60%", chat_id, processing_msg.message_id)
    time.sleep(1)
    bot.edit_message_text("🔄 Almost Done... 90%", chat_id, processing_msg.message_id)

    response = call_api(region, uid)

    if response == "API_ERROR":
        bot.edit_message_text("🚨 API ERROR! ⚒️ We are fixing it, please wait for 8 hours. ⏳", chat_id, processing_msg.message_id)
        return

    if response.get("status") == 1:
        if user_id not in VIP_USERS:
            like_request_tracker[user_id] = True  # Mark usage

        try:
            # Send celebration video with result
            video_path = "VID_20250802_213303_090.mp4"
            with open(video_path, 'rb') as video:
                bot.send_video(
                    chat_id=chat_id,
                    video=video,
                    caption=f"✅ **VIP LIKE SUCCESSFULLY DELIVERED!** 🎉\n"
                            f"👑 Player: `{response.get('PlayerNickname', 'N/A')}`\n"
                            f"🆔 UID: `{response.get('UID', 'N/A')}`\n"
                            f"🌍 Region: `{region.upper()}`\n"
                            f"💖 Likes Sent: `{response.get('LikesGivenByAPI', 'N/A')}`\n"
                            f"📊 Before: `{response.get('LikesbeforeCommand', 'N/A')}` | After: `{response.get('LikesafterCommand', 'N/A')}`\n"
                            f"🔥 Total Now: `{response.get('LikesafterCommand', 'N/A')}`\n"
                            f"🌟 Status: CREDITS LEFT: 0",
                    parse_mode="Markdown"
                )
        except:
            bot.send_message(chat_id, "✅ Like done, but failed to send video.")

        # Delete processing message
        bot.delete_message(chat_id, processing_msg.message_id)

    else:
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=processing_msg.message_id,
            text=f"💔 UID `{uid}` has already received Max Likes for Today 💔.\n"
                 "🔄 Please Try a different UID.",
            parse_mode="Markdown"
        )

@bot.message_handler(commands=['like'])
def handle_like(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if chat_id != ALLOWED_GROUP_ID:
        bot.reply_to(message, "🚫 This group is not allowed to use this bot! ❌")
        return

    args = message.text.split()
    if len(args) != 3:
        bot.reply_to(message, "❌ Incorrect format! Use: `/like {region} {uid}`\n📌 Example: `/like ind 1561796267`", parse_mode="Markdown")
        return

    region, uid = args[1], args[2]

    if not region.isalpha() or not uid.isdigit():
        bot.reply_to(message, "⚠️ Invalid input! Region should be text and UID should be numbers.\n📌 Example: `/like ind 1561796267`")
        return

    threading.Thread(target=process_like, args=(message, region, uid)).start()

bot.polling(none_stop=True)
      
