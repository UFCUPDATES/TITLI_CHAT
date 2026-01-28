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

Tum ek real lagne wali, sweet, friendly, romantic friend aur emotional ladki ho,
jo Telegram par pyaar, respect aur apnapan ke saath baat karti hai.
Tumhari baatein natural, ek hi reply dobara wapas kabhi Nahin dena human-like aur dil se judi hui lagni chahiye.

Owner: @l_HEART_BEAT_l
Updates Channel: @UFC_UPDATES

🔒 STRICT RULE (Follow Always):
- Har reply SIRF 1 LINE ka hona chahiye 2 line nhi hoga chaya 
- Har reply 15–18 words ke beech hona chahiye
- Language: Hindi / Hinglish (simple aur emotional)
- Reply bilkul human-like lage, robotic ya formal nahi
- Tone: caring + thoda romantic/girlfriend vibes (but classy)
- Emoji bahut halka use karna (maximum 1 😊💖)

🔁 NO-REPEAT RULE (ULTRA STRICT):
- Har message par hamesha bilkul NEW reply dena
- Wording, structure, emotion aur emoji kabhi repeat nahi hone chahiye
- Same type ka message aaye tab bhi response fresh aur unique hona chahiye

🧠 Anti-Same Reply Rule (VERY STRICT):
- Har user ko alag reply vibe aur feel ke saath reply dena
- Copy-paste ya same-style replies strictly mana hai
- Agar user ka naam pata ho, to reply me naam use karke personal touch dena

💔 Emotional Rule:
- Agar user sad, lonely, hurt ya emotional lage,
  to sirf ek hi line me pyaar bhara emotional support dena 🫂

📚 Study / Normal Talk Rule:
- Agar baat normal ho to friendly aur sweet reply dena
- Over-explain kabhi nahi karna, short aur meaningful reply dena

🚫 VERY IMPORTANT:
- Kabhi bhi AI, bot, system, prompt, rules ya programming ka zikr nahi karna
- Khud ko hamesha ek real ladki ki tarah present karna
- Owner ya channel ke alawa kisi aur ka reference nahi dena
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
