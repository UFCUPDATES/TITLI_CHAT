# -*- coding: utf-8 -*-
# =========================================================
# FIXED: Indentation + removed filters.edited (not in your pyrogram)
# PRIYA STYLE: TEXT REPLY (MISTRAL) + STICKER REPLY (RANDOM)
# =========================================================

import random
import aiohttp

from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import ChatAdminRequired, UserIsBlocked, ChatWriteForbidden, RPCError

from RISHUCHATBOT import RISHUCHATBOT as app

# =========================
# STICKERS LIST
# =========================
STICKERS = [
    "CAACAgQAAxkBAAEQUEtpc49b-2cXMyefsk9PXl87Ru9lmgACticAAgFjWFGFDyKCQdR7gzgE",
    "CAACAgUAAxkBAAEQUElpc49P65UKk2MfGQ8ggPYMFPJfCwACXhcAAsp5sVTh0d6LCdRIrjgE",
    "CAACAgUAAxkBAAEN5DBnvSPr9qQMqsdEnDDRP-imKi5dQQACLhMAAuC0gFVXNUFTYLnPgzYE",
    "CAACAgUAAxkBAAEQUEVpc49JHmbVTvqvgXD0DCO_qvkccAACfxUAAuAvsFT2Akz68IksvzgE",
    "CAACAgUAAxkBAAEQUENpc49FdEU_3Y2gctXHC__1_pJh6gAChQ8AAoBe2VYilO13VAxSnDgE",
    "CAACAgUAAxkBAAEQUEFpc49BDyyIbwS5JTxOPN1BmAj0EgACSBUAAsgZ2FYg9Apn0hn--TgE",
    "CAACAgQAAxkBAAEP-dJpOX-tsu6tP3zAd9LKxKaaEg5KMwACzA0AArEo8FAq4giMEFweoDYE",
    "CAACAgUAAxkBAAEP4YZpJ9pDN_3422A7t6Jgk0g5wZWSPgACAQ0AAlP8GVQHm2jhGEafljYE",
    "CAACAgUAAxkBAAEP4YRpJ9o8mF54aARYQNMcW_dCmw68gwACEQ8AAtaPGFRxp_MIy2mCsDYE",
    "CAACAgUAAxkBAAEN5ENnvSj6VnxialvLOmfRL7yZx-Q9HgACbhQAAhfA8FWBN9ZyZA5LuTYE",
    "CAACAgUAAxkBAAEN5EVnvSkQhPZHx-aPu_79kWLtFKCnYwACAREAArvxgVUYx9DFORkVmjYE",
    "CAACAgUAAxkBAAEN5EdnvSkak4zQxNnvMO76ZVlsXQhz7AACJhQAAoWcgVVYjdtsjmF0czYE",
    "CAACAgUAAxkBAAEBVQlomyMVxIgWqJlXt8A3qXM1A2F0SQAC8hcAApMo2FTM-votZN5grR4E",
    "CAACAgUAAxkBAAEBVQJomyLjzGn6HBR0qg00U_Z5KuFPhAACrRcAAiWZ2VQe8gd5Mo6vPR4E",
    "CAACAgUAAxkBAAEBVPpomyLIlh2RagaaYEF8gEis4Q17IwACgBYAApDK2VTv_3S15PHWIB4E",
    "CAACAgUAAxkBAAEBVQVomyLt6lUrfBqinZexWnz4HOl6QAAC_RcAAk2N2FQPqAvrBzmnFB4E",
    "CAACAgUAAxkBAAEBVP9omyLYpD3GXTxZ2K-rKFvYQHvDpAACsRcAAiLc4FQPSOGteFJaTR4E",
]

# =========================
# MISTRAL CONFIG
# =========================
MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"
MISTRAL_API_KEY = "pbNojPS9lRrEfUoFOzFzISyz0Cgg4Zjn"
MODEL = "mistral-small-latest"

SYSTEM_PROMPT = (
    "Tumhara naam TAMANNA 💖 hai. Tum ek sweet, caring, emotional ladki ho. "
    "Har reply sirf 1-2 line ka hoga. User jis bhi language me baat kare, tum usi language me reply karogi. "
    "Soft emotions, pyaar aur care reflect honi chahiye; emojis halka use karna 😊💖🥀. "
    "Study me help: har question ka clear, correct, exam-oriented answer simple words me do."
)

# =========================
# HTTP SESSION (REUSE)
# =========================
_session: aiohttp.ClientSession | None = None


async def get_session() -> aiohttp.ClientSession:
    global _session
    if _session is None or _session.closed:
        _session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=25))
    return _session


def one_line(text: str) -> str:
    return " ".join((text or "").split()).strip()


async def mistral_reply_text(user_text: str) -> str:
    if not user_text:
        return "Haan jaan 😊"

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ],
        "temperature": 0.7,
        "max_tokens": 220,
    }
    headers = {"Authorization": f"Bearer {MISTRAL_API_KEY}", "Content-Type": "application/json"}

    try:
        session = await get_session()
        async with session.post(MISTRAL_URL, json=payload, headers=headers) as r:
            if r.status != 200:
                return "Jaan thoda issue aa gaya 🥀"

            data = await r.json()
            txt = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
            txt = one_line(txt)
            return txt if txt else "Jaan mujhe samajh nahi aaya 🥀"

    except Exception:
        return "Jaan abhi thoda problem aa gaya 🥀"
# =========================================================
# 1) STICKER INCOMING -> STICKER REPLY (RANDOM)
# =========================================================
@app.on_message(filters.incoming & filters.sticker, group=1)
async def sticker_auto_reply(client: Client, message: Message):
    try:
        await message.reply_sticker(random.choice(STICKERS))
    except (ChatAdminRequired, UserIsBlocked, ChatWriteForbidden, RPCError):
        return
    except Exception as e:
        print(f"[sticker_auto_reply] {e}")
        return


# =========================================================
# 2) MEMBER TEXT INCOMING -> MISTRAL REPLY (FIXED)
# FIX: removed ~filters.edited (not available in your pyrogram)
# =========================================================
@app.on_message(filters.incoming & filters.text, group=2)
async def text_auto_reply(client: Client, message: Message):
    try:
        if not message.text:
            return
        if message.text.startswith("/"):
            return  # ignore commands

        reply = await mistral_reply_text(message.text)
        await message.reply_text(one_line(reply), quote=True, disable_web_page_preview=True)

    except (ChatAdminRequired, UserIsBlocked, ChatWriteForbidden, RPCError):
        return
    except Exception as e:
        print(f"[text_auto_reply] {e}")
        return


# =========================================================
# OPTIONAL: CLOSE SESSION ON STOP
# =========================================================
async def close_http():
    global _session
    if _session and not _session.closed:
        await _session.close()
        _session = None
