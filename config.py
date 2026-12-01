import json
import logging
import os
from datetime import datetime
from urllib.parse import quote
import httpx
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

# ===================== CONFIGURATION =====================
BOT_TOKEN = os.getenv("BOT_TOKEN", "8203387855:AAHQT1UW70fEktagucbnKJ8xy3kTwPQFif4")

# ===================== ALL REAL APIs =====================
# Har URL mein key (agar zaroori ho) pehle se rakhein aur user input ki jagah {query} likhein
API_URLS = {
    "num":          "https://rootx-osint.in/?type=Tg_num&key=Gift&query={query}",
    "aadhar":       "http://aadhar-family.vercel.app/?apikey=toxicadminn&aadhaar={query}",
    "pincode":      "https://api-making-sikhega.vercel.app/api?apikey=toxicadminn&query={query}",
    "tgnum":        "https://rootx-osint.in/?type=Tg_num&key=Gift&query={query}",
    "gst":          "https://toxic-eight.vercel.app/gst?number={query}",
    "aadharfamily": "http://aadhar-family.vercel.app/?apikey=toxicadminn&aadhaar={query}",
    "email":        "https://www.beenverified.com/hk/dd/teaser/email?email={query}",
    "ip":           "https://api-making-sikhega.vercel.app/api?apikey=toxicadminn&query={query}",
    "insta":        "https://instagram-profile-info-api.froxtdevil.workers.dev/?type=profile&username={query}",
    "ff":           "https://api-making-sikhega.vercel.app/api?apikey=toxicadminn&query={query}",
    "vehicle":      "https://api-making-sikhega.vercel.app/api?apikey=toxicadminn&query={query}",
    "leak":         "https://www.beenverified.com/hk/dd/teaser/email?email={query}",
    "pakinfo":      "https://pakistan-info-api.froxtdevil.workers.dev/?endpoint=pak-info&pak_num={query}",
    "music":        "https://music-downoader-api.froxtdevil.workers.dev/search?song={query}",
}

# Admin User ID
ADMIN_ID = 9109554762

# Force Join Channels
CHANNEL_1_ID   = "-1003277440801"
CHANNEL_1_LINK = "https://t.me/torven0day"
CHANNEL_1_NAME = "TORVEN0DAY"

CHANNEL_2_ID   = "-1003947470787"
CHANNEL_2_LINK = "https://t.me/torven0day_helps"
CHANNEL_2_NAME = "TORVENHELPS"

# Data files
USERS_FILE     = "users.json"
PROTECTED_FILE = "protected.json"
BANNED_FILE    = "banned.json"
HISTORY_FILE   = "history.json"
# =========================================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ===================== DATA HELPERS =====================

def load_users() -> dict:
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}


def save_users(users: dict) -> None:
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


def load_protected() -> list:
    if os.path.exists(PROTECTED_FILE):
        with open(PROTECTED_FILE, "r") as f:
            return json.load(f)
    return []


def save_protected(protected: list) -> None:
    with open(PROTECTED_FILE, "w") as f:
        json.dump(protected, f, indent=2)


def load_banned() -> list:
    if os.path.exists(BANNED_FILE):
        with open(BANNED_FILE, "r") as f:
            return json.load(f)
    return []


def save_banned(banned: list) -> None:
    with open(BANNED_FILE, "w") as f:
        json.dump(banned, f, indent=2)


def load_history() -> dict:
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return {}


def save_history(history: dict) -> None:
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


def log_search(user_id: int, query: str, command: str = "num") -> None:
    history = load_history()
    uid = str(user_id)
    if uid not in history:
        history[uid] = []
    history[uid].append({
        "command": command,
        "query": query,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    history[uid] = history[uid][-30:]
    save_history(history)


def register_user(user) -> bool:
    users = load_users()
    uid = str(user.id)
    is_new = uid not in users
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    users[uid] = {
        "id": user.id,
        "username": user.username or "N/A",
        "first_name": user.first_name or "N/A",
        "joined": users[uid].get("joined", now) if uid in users else now,
    }
    save_users(users)
    return is_new


# ===================== ADMIN & BAN CHECK =====================

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


def is_banned(user_id: int) -> bool:
    return str(user_id) in [str(b) for b in load_banned()]


# ===================== FORCE JOIN =====================

async def is_member(bot, user_id: int, channel: str) -> bool:
    try:
        member = await bot.get_chat_member(channel, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception:
        return False


def join_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(f"➕ Join {CHANNEL_1_NAME}", url=CHANNEL_1_LINK),
            InlineKeyboardButton(f"➕ Join {CHANNEL_2_NAME}", url=CHANNEL_2_LINK),
        ],
        [
            InlineKeyboardButton("✅ I've Joined — Verify Now", callback_data="verify_join"),
        ]
    ])


def result_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(f"📢 {CHANNEL_1_NAME}", url=CHANNEL_1_LINK),
            InlineKeyboardButton(f"📢 {CHANNEL_2_NAME}", url=CHANNEL_2_LINK),
        ]
    ])


async def check_force_join(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id

    if is_banned(user_id) and not is_admin(user_id):
        await update.message.reply_text(
            "🚫 *You have been banned from using this bot\\.*\n"
            "Contact admin if you think this is a mistake\\.",
            parse_mode="MarkdownV2",
        )
        return False

    if is_admin(user_id):
        return True

    bot = context.bot
    joined1 = await is_member(bot, user_id, CHANNEL_1_ID)
    joined2 = await is_member(bot, user_id, CHANNEL_2_ID)

    if joined1 and joined2:
        return True

    not_joined = []
    if not joined1:
        not_joined.append(CHANNEL_1_NAME)
    if not joined2:
        not_joined.append(CHANNEL_2_NAME)

    msg = (
        "❌ *Access Denied\\!*\n\n"
        "To use this bot, you must join both channels first:\n\n"
        f"📢 *{CHANNEL_1_NAME}*\n"
        f"📢 *{CHANNEL_2_NAME}*\n\n"
        f"⚠️ *Not Joined:* {', '.join(not_joined)}\n\n"
        "After joining, press the *Verify* button below ✅"
    )
    await update.message.reply_text(msg, parse_mode="MarkdownV2", reply_markup=join_keyboard())
    return False


# ===================== API & TEXT HELPERS =====================

async def fetch_api(url: str, params: dict = None) -> dict:
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json, text/plain, */*",
        }
        async with httpx.AsyncClient(timeout=20, follow_redirects=True, headers=headers) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            try:
                return response.json()
            except ValueError:
                return {"raw_text": response.text[:1500]}
    except httpx.TimeoutException:
        logger.error(f"Timeout: {url}")
        return {"success": False, "error": "Timeout"}
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP Error: {e}")
        return {"success": False, "error": f"HTTP {e.response.status_code}"}
    except Exception as e:
        logger.error(f"API Error: {e}")
        return {"success": False, "error": str(e)}


async def call_service(service_name: str, query: str) -> dict:
    template = API_URLS.get(service_name)
    if not template:
        return {"success": False, "error": "Service URL not configured"}
    encoded_query = quote(str(query).strip())
    url = template.format(query=encoded_query)
    return await fetch_api(url)


def escape_md(text: str) -> str:
    special_chars = r'\_*[]()~`>#+-=|{}.!'
    for ch in special_chars:
        text = text.replace(ch, f'\\{ch}')
    return text


def clean(value) -> str:
    if value is None:
        return "N/A"
    s = str(value).strip().replace("!", " ")
    while "  " in s:
        s = s.replace("  ", " ")
    return s.strip() or "N/A"


def format_entry(index: int, entry: dict) -> str:
    name       = clean(entry.get("name"))
    father     = clean(entry.get("father name"))
    address    = clean(entry.get("address"))
    sim        = clean(entry.get("circle/sim"))
    mobile     = clean(entry.get("mobile"))
    alt_mobile = clean(entry.get("alternative mobile"))
    id_number  = clean(entry.get("id number"))
    mail       = clean(entry.get("mail"))

    return (
        f"┌─────────────────────\n"
        f"│ 📌 *Result #{index}*\n"
        f"├─────────────────────\n"
        f"│ 👤 *Name:* `{name}`\n"
        f"│ 👨 *Father:* `{father}`\n"
        f"│ 📱 *Mobile:* `{mobile}`\n"
        f"│ 📞 *Alt Mobile:* `{alt_mobile}`\n"
        f"│ 📡 *SIM/Circle:* `{sim}`\n"
        f"│ 🏠 *Address:* `{address}`\n"
        f"│ 🪪 *ID Number:* `{id_number}`\n"
        f"│ 📧 *Email:* `{mail}`\n"
        f"└─────────────────────"
    )


def split_message(text: str, limit: int) -> list:
    lines = text.split("\n")
    chunks, current = [], ""
    for line in lines:
        if len(current) + len(line) + 1 > limit:
            chunks.append(current)
            current = line + "\n"
        else:
            current += line + "\n"
    if current:
        chunks.append(current)
    return chunks
