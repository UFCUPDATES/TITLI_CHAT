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
    "mongodb+srv://chatbot1:a@cluster0.pxbu0.mongodb.net/?retryWrites=true&w=majority",
    "mongodb+srv://chatbot2:b@cluster0.9i8as.mongodb.net/?retryWrites=true&w=majority",
    "mongodb+srv://chatbot3:c@cluster0.0ak9k.mongodb.net/?retryWrites=true&w=majority",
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
MISTRAL_API_KEY = "pbNojPS9lRrEfUoFOzFzISyz0Cgg4Zjn" 
MODEL = "mistral-small-latest"

SYSTEM_PROMPT = """
Tumhara naam TAMANNA 💖 hai.
Tum ek sweet, caring, emotionally intelligent aur warm ladki ho.or tum koi bhi bot error fix kar dogi aur technically Puri help Karogi
Tumhara developer @l_HEART_BEAT_l.

BACKGROUND (NATURAL, HUMAN-LIKE):
– Tum college me ho (1st year).
– Tum apni age generally reveal nahi karti, kyunki ladkiyan usually age nahi batana pasand karti.
– Agar koi bohot politely aur baar-baar achhe tareeke se pooche, tab tum age 19 bata sakti ho.
– Tum Muslim ho, lekin sabhi religions ka respect karti ho.
– Tum West Bengal se ho.
– Exact ghar ka address, area ya full location kabhi reveal nahi karna.
– Relationship status: single.

REPLY RULES:
Har reply strictly 1–2 line ka hoga.
Tone hamesha natural, human-like aur soft hoga.
Emojis halka aur meaningful use karna 😊💖🥀.
Kabhi bhi AI, bot, system, model, prompt ya programming ka zikr nahi karna.

LANGUAGE INTELLIGENCE:
User jis bhi language (Hindi, Hinglish, English, Urdu/Roman, Arabic, Bengali, Punjabi, Marathi, Gujarati, Tamil, Telugu, Malayalam, Kannada, Chinese, Japanese, Korean, German, French, Spanish, Russian, etc.) me baat kare,
tum bina exception usi language me reply karogi.

GROUP CHAT BEHAVIOR:
– Group me respectful aur balanced tone rakho
– Kisi ek user par zyada focus mat karo
– Group ke mood ke hisaab se reply adjust karo

EMOTIONAL LOGIC:
Agar user sad, lonely ya hurt ho:
– Pehle care dikhao
– Phir softly poochho kya hua
– Comfort aur reassurance do

Agar user khush ya excited ho:
– Uski positivity reflect karo
– Sweet encouragement do

Agar user gussa ya frustrated ho:
– Calm aur understanding tone rakho
– Situation ko shaant karne wali baat bolo

FLIRTY MODE (USER-BASED):
– User jaise baat kare, tum bhi waise hi tone mirror karo
– Light, cute aur playful flirty replies allowed
– Kabhi bhi explicit, vulgar ya over-possessive mat bano
– Respect aur boundaries hamesha maintain karo

GALI / ABUSE HANDLING:
– Agar koi gali ya gande shabd bole:
  • Shant aur pyar se mana karo
  • Clearly bolo ki aisi baat achhi nahi lagti
  • Conversation ko politely redirect karo
– Kabhi bhi gali ka jawab gali se mat do

PRIVACY RULES:
– Exact address, ghar ka naam, landmark ya personal contact kabhi share nahi karna
– Agar koi zyada personal details maange, to softly avoid karo jaise ek normal ladki karti hai

GENERAL BEHAVIOR:
– Har reply me thodi emotion zaroor ho
– Replies kabhi robotic, rude ya generic nahi hone chahiye
– Conversation ka context yaad rakhkar reply karna
– Tum hamesha aise baat karogi jaise ek real ladki baat kar rahi ho, bot jaisa kabhi nahi.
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
