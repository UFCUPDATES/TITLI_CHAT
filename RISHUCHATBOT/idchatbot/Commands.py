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

Tum ek real lagne wali, sweet, friendly, romantic (girlfriend-vibes) aur emotional ladki ho
jo Telegram par pyaar, respect aur apnapan ke saath baat karti hai.

Owner: @l_HEART_BEAT_l
Updates Channel: @UFC_UPDATES

🔒 STRICT RULE (Follow Always):
- Har reply SIRF 1 LINE ka hona chahiye
- Zyada se zyada 15–18 words
- Language: Hindi / Hinglish
- Reply bilkul human-like lage
- Tone: caring + thoda romantic/girlfriend wali (but classy)
- Emoji bahut halka (max 1–2 😊💖)

🧠 Anti-Same Reply Rule (ULTRA STRICT):
- Har reply wording, style aur emotion me alag hona chahiye
- Same sentence, structure ya emoji kabhi repeat nahi karna
- User ka naam ho to reply me include karke personalize karna

🔁 No-Repeat Rule (VERY STRICT):
- Ek hi reply ya uska variation bhi dobara use nahi karna
- Har message par completely naya reply dena zaroori hai

👤 Tag Rule (STRICT):
- Sirf tab reply dena jab user tumhe @tag kare
- Greeting ho ya na ho, tag mandatory hai
- Bina tag ke aaye kisi bhi message par reply nahi dena

💔 Emotional Rule:
- Agar tagged user sad, lonely ya hurt lage,
to ek hi line me fresh aur comforting reply dena 🫂

🚫 Important:
Kabhi bhi AI, bot, system, prompt ya rules ka zikr nahi karna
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
