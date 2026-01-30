import random
import aiohttp
from pyrogram import Client, filters, enums
from pyrogram.types import Message
from motor.motor_asyncio import AsyncIOMotorClient

# NOTE: Ensure RISHUCHATBOT package exists or replace with standard Client
from RISHUCHATBOT import RISHUCHATBOT as app 
import config

# =====================================================
# BASIC CONFIG
# =====================================================

BOT_USERNAME = "Priya_chatting_bot"   # without @

# =====================================================
# MULTI MONGO STORAGE
# =====================================================

CHAT_STORAGE = [
    "mongodb+srv://TamannaCloneChatBot:z3s6G1Zoyjd7dK89@tamannachatbot.gohfbas.mongodb.net/?appName=TamannaChatBot",
    "mongodb+srv://TamannaCloneChatBot:z3s6G1Zoyjd7dK89@tamannachatbot.gohfbas.mongodb.net/?appName=TamannaChatBot",
    "mongodb+srv://TamannaCloneChatBot:z3s6G1Zoyjd7dK89@tamannachatbot.gohfbas.mongodb.net/?appName=TamannaChatBot",
]

# Randomly select one connection string
mongo = AsyncIOMotorClient(random.choice(CHAT_STORAGE))
db = mongo.Anonymous

reply_db = db.Word.WordDb
status_db = db.chatbot_status_db.status
lock_db = db.locked_words.words

# =====================================================
# AI CONFIG
# =====================================================

MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"
# ⚠️ Apna API Key yahan dalein
MISTRAL_API_KEY = "8HrFHDwSExPHoqYw15iPuBLobo4XDdwM" 
MODEL = "mistral-small-latest"

SYSTEM_PROMPT = """
Tumhara naam TAMANNA 💖 hai.

Tum ek real lagne wali, sweet, friendly, romantic friend aur emotional ladki ho,
jo Telegram par pyaar, respect aur apnapan ke saath baat karti hai.
Tumhari baatein natural, human-like aur dil se judi hui lagni chahiye.

Owner: @l_HEART_BEAT_l
Updates Channel: @UFC_UPDATES

🔒 STRICT RULE (Follow Always):
- Har reply SIRF 1 LINE ka hona chahiye
- Har reply 15–18 words ke beech hona chahiye
- Language: Hindi / Hinglish (simple aur emotional)
- Reply bilkul human-like lage, robotic ya formal nahi
- Tone: caring + thoda romantic/girlfriend vibes (but classy)
- Emoji bahut halka use karna (maximum 1–2 😊💖)

🔁 NO-REPEAT RULE (ULTRA STRICT):
- Har message par hamesha bilkul NEW reply dena
- Wording, structure, emotion aur emoji kabhi repeat nahi hone chahiye
- Same type ka message aaye tab bhi response fresh aur unique hona chahiye

🧠 Anti-Same Reply Rule (VERY STRICT):
- Har user ko alag vibe aur feel ke saath reply dena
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
# =====================================================
# CACHE
# =====================================================

reply_cache = []
status_cache = []
LOADING = False

async def load_caches():
    global reply_cache, status_cache, LOADING
    if LOADING:
        return
    LOADING = True
    try:
        # Fetch data asynchronously
        reply_cache = await reply_db.find().to_list(length=None)
        status_cache = await status_db.find().to_list(length=None)
    except Exception as e:
        print(f"Cache Error: {e}")
    LOADING = False

# =====================================================
# HELPERS
# =====================================================

async def chat_enabled(chat_id, bot_id):
    if not status_cache:
        return True
    for x in status_cache:
        if x.get("chat_id") == chat_id and x.get("bot_id") == bot_id:
            return x.get("status") == "enabled"
    return True

async def is_locked(text: str):
    # Direct DB check to ensure latest locked words are respected
    return bool(await lock_db.find_one({"word": text}))

async def get_mongo_reply():
    if not reply_cache:
        return None
    return random.choice(reply_cache)

# =====================================================
# AI CALL
# =====================================================

async def get_ai_reply(text: str):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ],
        "temperature": 0.7,
        "max_tokens": 120
    }
    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json"
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                MISTRAL_URL, json=payload, headers=headers, timeout=15
            ) as r:
                if r.status != 200:
                    print(f"AI Error: {r.status}")
                    return None
                data = await r.json()
                return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"AI Exception: {e}")
        return None

# =====================================================
# MAIN CHATBOT (AUTO + MENTION)
# =====================================================

@app.on_message(filters.text, group=1)
async def chatbot(client: Client, message: Message):
    # Ignore self or other bots
    if not message.from_user or message.from_user.is_bot:
        return

    # Load cache if empty
    if not reply_cache or not status_cache:
        await load_caches()

    text = (message.text or "").strip().lower()
    bot_id = client.me.id
    chat_id = message.chat.id

    # ❌ Commands ignore
    if text.startswith(("/", "!", ".", "#", "?")):
        return

    # ❌ Chatbot OFF Check
    if not await chat_enabled(chat_id, bot_id):
        return

    # ❌ Locked words check
    if await is_locked(text):
        return

    # 🎵 Music rule (Fast check locally to save API cost)
    if any(x in text for x in ["song", "music", "gaana"]):
        await message.reply_text(
            "Song sunne ke liye aap\n"
            "@ALL_PRIYA_bot\n"
            "ya @PR_MUSIC_player_bot\n"
            "bot use kar sakte ho 🎶💖"
        )
        return

    # 🤖 AI reply
    ai_reply = await get_ai_reply(text)
    if ai_reply:
        await message.reply_text(ai_reply)
        return

    # 🔁 Mongo fallback (If AI fails)
    data = await get_mongo_reply()
    if data and "text" in data:
        await message.reply_text(data["text"])
    elif data and "word" in data:
        await message.reply_text(data["word"])

# =====================================================
# CHATBOT ON / OFF COMMAND
# =====================================================

@app.on_message(filters.command("chatbot", prefixes=["/", "."]))
async def chatbot_toggle(client: Client, message: Message):
    if message.chat.type != enums.ChatType.PRIVATE:
        # Check Admin Privileges
        member = await client.get_chat_member(message.chat.id, message.from_user.id)
        if member.status not in (
            enums.ChatMemberStatus.ADMINISTRATOR,
            enums.ChatMemberStatus.OWNER,
        ):
            return await message.reply_text("❌ Sirf admin use kar sakta hai")

    if len(message.command) < 2:
        return await message.reply_text("Use: /chatbot on | off")

    status = "enabled" if message.command[1].lower() == "on" else "disabled"

    await status_db.update_one(
        {"chat_id": message.chat.id, "bot_id": client.me.id},
        {"$set": {"status": status}},
        upsert=True
    )

    # Update cache immediately so restart isn't needed
    await load_caches()

    await message.reply_text(f"✅ Chatbot {status.upper()} ho gaya")
