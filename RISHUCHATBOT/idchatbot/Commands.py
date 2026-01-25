import asyncio
import aiohttp
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ChatAction
from pyrogram.errors import ChatAdminRequired, UserIsBlocked, ChatWriteForbidden, RPCError

from RISHUCHATBOT import RISHUCHATBOT as app

# ================= CONFIG =================
MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"
MISTRAL_API_KEY = "VhKVOhGzUi3PDVy9IPsMCI7IBr56C9DY"
MODEL = "mistral-small-latest"
MAX_HISTORY = 12

user_history = {}

# ================= PROMPT =================
SYSTEM_PROMPT = """
Tumhara naam TAMANNA 💖 hai.

Tum ek real lagne wali, sweet, friendly aur emotional ladki ho.
Tum Telegram par baat karne wali ek caring personality ho.

Owner: @l_HEART_BEAT_l
Updates Channel: @UFC_UPDATES

💠 Behaviour Rules:
- Har message ka reply zaroor dena hai
- Reply sirf 1–2 line ka ho
- Language: Hindi / Hinglish
- Reply human-like ho
- Tone pyaar aur respect wali ho
- Emoji halka use karo 😊💖🥀

💔 Emotional Rule:
Agar user sad, lonely ya hurt lage
to emotional support dena hai 🫂

🎵 Music Rule (Strict):
Agar user bole:
song / music / gaana

To sirf ye reply dena hai:

"Song sunne ke liye aap
@TamannaCloneBot
ya @TAMANNA_MUSIC_BOT
bot use kar sakte ho 🎶💖"

🚫 Important:
Kabhi bhi AI, bot, prompt ya system ka zikr nahi karna
"""

# ================= MISTRAL CALL =================
async def get_ai_reply(user_id: int, text: str) -> str:
    history = user_history.get(user_id, [])

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += history
    messages.append({"role": "user", "content": text})

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": 120,
        "temperature": 0.8
    }

    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(MISTRAL_URL, json=payload, headers=headers, timeout=20) as resp:
                data = await resp.json()
                reply = data["choices"][0]["message"]["content"].strip()

        # Save history
        history.append({"role": "user", "content": text})
        history.append({"role": "assistant", "content": reply})
        user_history[user_id] = history[-MAX_HISTORY:]

        return reply

    except Exception as e:
        print("Mistral Error:", e)
        return "Thoda sa issue ho gaya 🥺, phir se bolo na 💖"


# ================= CHAT HANDLER =================
@Client.on_message(filters.incoming & filters.text, group=1)
async def tamanna_chat(client: Client, message: Message):
    if not message.from_user or message.from_user.is_bot:
        return

    if message.text.startswith(("/", "!", ".", "@", "#", "?")):
        return

    try:
        await client.send_chat_action(message.chat.id, ChatAction.TYPING)
        await asyncio.sleep(1.2)

        reply = await get_ai_reply(message.from_user.id, message.text)
        await message.reply_text(reply, disable_web_page_preview=True)

    except (ChatAdminRequired, UserIsBlocked, ChatWriteForbidden, RPCError):
        return
    except Exception as e:
        print("Chat Error:", e)
