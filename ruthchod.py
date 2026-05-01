import asyncio
import os
import json
import random
import time
import uuid
import logging
import shutil
import sys


if sys.platform == "win32":
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except Exception:
        pass

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"

logging.basicConfig(level=logging.WARNING)

AUTO_OPTIMIZE_INTERVAL = 1
COMMAND_TIMEOUT = 100
MAX_CACHE_SIZE = 5000

bot_start_time = time.time()

def get_uptime():
    """Calculates and formats the total uptime of the bot script."""
    uptime = int(time.time() - bot_start_time)
    hours = uptime // 3600
    minutes = (uptime % 3600) // 60
    seconds = uptime % 60
    return f"{hours}h {minutes}m {seconds}s"

TOKENS = [
    "8427655375:AAH9PCLe8fldROlSwaBiKwEvTDAA_uKb6oE",

"8661166665:AAH9cgbJ7RDVGY45dhDuJyyl-Y38QvPsOaE",

"8601852127:AAFe0wpZwNuRqJUZUIskxDhy7Rf34vG9GrY",

"8314595817:AAEp2uGxTsC6HPzDZfj9HGBye32rPAHBbk4",

"8610812287:AAF8qvZhaR3RzIx8yXN8tijl8nKTB91cmT4",

"7340958679:AAEsiqbSfC8RlhtSYpROPuDGRm8Vp5DYsC4",

"8763379834:AAEk6IX0rrSBjUtyTmXYs98vImYgwlfqSfA",

"8705519389:AAFXjTPYGyanCD9oVYMtuP5HqxPsc-7-9Kg",

"7391053722:AAHdSjG8ZI7y4O7i9PMiVzF-i1DPftTa-kc",

"8678531268:AAFznpfQ06Qe0HgXMVYN9x6yjDiQ8hQwx3A",

"8592550139:AAEUP_ZD_wz4obDFgShQgjYX3Av_UxsXvSU"
 
]

OWNER_ID = 7953083602
SUDO_FILE = "mafi_sudo.json"
DB_FILE = "mafi_db.json"

global_storage = os.path.join(os.path.dirname(__file__), 'downloads', 'global')
os.makedirs(global_storage, exist_ok=True)

chars = {
      'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ғ', 'g': 'ɢ',
    'h': 'ʜ', 'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ', 'm': 'ᴍ', 'n': 'ɴ',
    'o': 'ᴏ', 'p': 'ᴘ', 'q': 'ǫ', 'r': 'ʀ', 's': 's', 't': 'ᴛ', 'u': 'ᴜ',
    'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x', 'y': 'ʏ', 'z': 'ᴢ',
    'A': 'ᴀ', 'B': 'ʙ', 'C': 'ᴄ', 'D': 'ᴅ', 'E': 'ᴇ', 'F': 'ғ', 'G': 'ɢ',
    'H': 'ʜ', 'I': 'ɪ', 'J': 'ᴊ', 'K': 'ᴋ', 'L': 'ʟ', 'M': 'ᴍ', 'N': 'ɴ',
    'O': 'ᴏ', 'P': 'ᴘ', 'Q': 'ǫ', 'R': 'ʀ', 'S': 's', 'T': 'ᴛ', 'U': 'ᴜ',
    'V': 'ᴠ', 'W': 'ᴡ', 'X': 'x', 'Y': 'ʏ', 'Z': 'ᴢ'
}

def font(text: str) -> str:
    """Converts standard text into a stylized small-caps font."""
    return "".join(chars.get(c, c) for c in text)

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandObject
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile, ReactionTypeEmoji
from aiogram.enums import ParseMode

SUDO_USERS = {OWNER_ID}
username_to_id = {}
user_names = {}

muted_users = set()
reply_mafi_targets = set()
targetslide_targets = {}
react_targets = {}  # Format: {user_id: "emoji"}

VALID_REACTS = ["🤣", "😭", "🔥", "🤪", "❤️","💩",]

def load_data():
    """Loads database variables from JSON files safely."""
    if os.path.exists(SUDO_FILE):
        try:
            with open(SUDO_FILE, 'r') as f:
                for uid in json.load(f): SUDO_USERS.add(int(uid))
        except Exception: pass
        
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r') as f:
                data = json.load(f)
                for u in data.get("muted", []): muted_users.add(u)
                for u in data.get("reply_mafi", []): reply_mafi_targets.add(u)
                for k, v in data.get("targetslide", {}).items(): targetslide_targets[int(k)] = v
                for k, v in data.get("user_names", {}).items(): user_names[int(k)] = v
                for k, v in data.get("react_targets", {}).items(): react_targets[int(k)] = v
        except Exception as e:
            print(f"{RED}[DB] Error loading DB: {e}{RESET}")

def save_sudo():
    """Saves the Sudo users list to a JSON file."""
    with open(SUDO_FILE, 'w') as f:
        json.dump(list(SUDO_USERS), f)

def save_db():
    """Serializes memory structures and saves to the DB file."""
    data = {
        "muted": list(muted_users),
        "reply_mafi": list(reply_mafi_targets),
        "targetslide": targetslide_targets,
        "user_names": user_names,
        "react_targets": react_targets
    }
    with open(DB_FILE, 'w') as f:
        json.dump(data, f)

load_data()

# mafia
bots = []
bot_usernames = []

# mafi kwng
group_tasks = {}
keng_tasks = {}
spmnc_tasks = {}
slidespam_tasks = {}
spm_loop_tasks = {}
rspm_tasks = {}
sticker_spm_tasks = {}
gif_spm_tasks = {}
media_spm_tasks = {}
voice_spm_tasks = {}
pfp_tasks = {}

# Delays 
swipe_mode = {}
nc_delays = {}
spm_delays = {}
rspm_delays = {}
pfp_delays = {}
REPLY_MAFI_DELAY = 0.2

known_chats = set()
known_users = set()
active_menus = {}
group_leaders = {}

async def get_group_leader(chat_id: int):
    """Returns the first bot from TOKENS that is actually an active member of the given group."""
    if chat_id in group_leaders:
        leader = group_leaders[chat_id]
        try:
            await leader.get_chat_member(chat_id, leader.id)
            return leader
        except:
            del group_leaders[chat_id]
    for b in bots:
        try:
            await b.get_chat_member(chat_id, b.id)
            group_leaders[chat_id] = b
            return b
        except:
            continue
    return None

def stop_task_group(task_dict, key):
    """Safely clears tasks from a given dictionary key."""
    if key in task_dict:
        task_dict[key].clear()
        del task_dict[key]
        return True
    return False

async def delayed_task(delay: float, coro):
    """Utility wrapper to add a delay before awaiting a coroutine."""
    await asyncio.sleep(delay)
    await coro

RAID_TEXTS = ["2-3 ⱮƛӇƖƝЄ ӇƲЄ ƝƛӇƖ ӇƛƓƝЄ ԼƓЄ ", "ⱦєяє ɠɦαя кι αυятση кι вяα ƒαα∂ к αρηα кυятα ѕιℓωαυ яη∂ук ", "ƓƦƖƁ Ɱƛ Ƙ ƁƛƇӇƳ ƓӇƛƦ ⱮЄ ƛƬƬƛ ԼЄ ƛƛ ", "ƊӇƛƬ яη∂ιкєу ", "ƬЄƦƖ Ɱƛƛ Ƙƛ ƁӇƧƊƛ ", "Ƭєяι мα к вσѕ∂є м αιѕα ℓαт мαяυggα ηα gαтє ωαу σƒ ιη∂ια вαη נαєggα ", "ꪶ  ⱠƲƝ ƬЄ Ɣƛʝ ꪻ♡︎ ", "уααя αρηι мα мт ηυηgу кя ", "Ƭяу мσм кє ѕαтн вα∂ мαηηєяѕ кя∂υggα ", "ƬЄƦƖ Ɱƛ ƇӇƠƊƲƝ ", "ƬЄƦƖ Ɱƛ Ƙ ƁӇƠƧƊƛ ⱮƛƊƦƇӇƠƊ ", "ⱮƛƇƇӇƛƦ ƬⱮƘƇ ", "Ƭєяу мαα кσ qαвαя ηαѕєєв ηα нσ яη∂укє ", "ƲƬӇ яη∂к кυттє ", "ƤƛƦԼЄ Ɠ ƘӇƛЄƓƛ ƘƳƛ ƬƠⱮⱮƳ ", "ƁƖӇƛƦƖ ƓƛƝƓ ƬЄƦƖ Ɱƛ ƇӇƠƊƲƝ ", "ƬƲⱮ ƧƁ ƘƲƬƬƠ ƘƖ ʝӇƲƝƊ ƘƖ ⱮƘƁ ", "ƓƇ ԼЄƑƬ ԼЄ яη∂ιвαℓα ", "Ƭєяι мαα кι ƈнσтι ραкα∂ кє ∂єєωαя мє мααяυηgα ∂нαм ∂нαм кι αωααנ ααуєgι ", "ƁӇƛƓƝƛ ⱮƛƝƛ ӇƳ ƬⱮƘƁ ", "ƘƖ ⱮƘƁ ƳƦ ƁӇƛƓ ƘЄƧЄ ƦӇЄ ӇƠ ƓƛƦƖƁƠ ", "ƬⱮƘƇ ", "ƬⱮƘƁ ", "ƬƁƘƇ ", "ƦƝƊƘ ƁƛƇӇƳ ", "ƠƳЄ ƬƠⱮⱮƳ ƲƬӇ ƁӇƛƓƝƛ ƝƳ ӇƛƖ "]
NCEMO_EMOJIS = ["🎀", "👑", "😂", "🤪", "👻", "❤️", "🌺", "🧊", "✅", "😹", "😻", "💦", "🤍", "🖤", "🤎", "💜", "💙", "❤️", "🧡", "💛", "💚", "💦", "🧑🏻‍✈️", "👮🏻", "🧑🏻‍🎓", "🦋", "🐳", "🎚️", "💸", "🕯️", "❔", "❌", "⚕️", "➿", "✖️", "➰", "™️", "💠", "♻️", "🈲", "🈹", "🈵", "🈴", "㊗️", "‼️", "🍡", "🍧", "🍭", "🐙", "🍃", "🤸🏻", "🤷🏻", "😱", "🤣", "👾", "💤", "💢", "♥️", "💟", "❄️", "🐕", "🕸️", "🍥", "🚙", "🚗", "🚐", "🚚", "🚜", "🚌", "🔫", "🎛️", "🪙", "🖱️", "🪢"]
SWIPE_TEXTS = ["NAME ƘƠ ƤEʟƬE ӇƲE EƝƬƦƳ 🤣😎❤️‍🔥","NAME ƬEƦƖ Ɱƛƛ ƘƖ ƇӇƲƬ ⱮE ʟƠƲƊƛ ⱮƛƊƛƦƇӇƠƊ 😂🩷🤚🏼","NAME ƦEƤʟƳ ƘƛƦ ƓƛƦƖƁ ƊƛƦ ƘƳƲ ƦƛӇƛ Ӈ 😁🤙🏼🤍","NAME ƇӇƛʟ ƬEƦƖ Ɱƛ ƇӇƠƊƲ ƤƛƬƛƘ ƤƛƬƛƘ ƘE 🤪👻🩶","NAME ƇӇƲƊƘE ƧƤƛⱮ ƳƛӇƖ ƛƲƘƛƬ Ӈ ƬEƦƖ ƓƛƦƖƁ 😹🩵🙌🏼","ƇƤ ƘƛƦ NAME ƓƛƦƖƁ ƁӇƛƛƓ ⱮƬ ƇӇƠƬEƳ 😂🩶🤚🏼","NAME ƘƖ ⱮƲⱮⱮƳ ƘƠ ƦƝƊƖ ƁƛƝƛ ƊƲƝƓƛ ӇEӇEӇE 🤣💖✌🏼","NAME ƘE ƁƛƛƤ ⱮƛƑƖƛ ƳEӇ ӇƛƖ ƖƝƘƖ Ɱƛƛ ƘE ƳƛƛƦ 😆🩶🤚🏼","ƘƛƁƛƊƖ ƔƛʟE NAME ƘƖ ⱮƘƁ 🤣👻💗","ƛƦEƳ NAME ƘƖ ⱮƘƁ ƳƛƛƦ ƁӇƛƓ ƘƛƖƧE ƦӇE ӇƠ ƓƛƦƖƁƠ 😤👻💞","ƛƦEƳ NAME ⱮƛƇƇӇƛƦ ƬⱮƘƇ 😂🩷✌🏾","NAME ƬƲ ʟƛƊӇEƓƛ ӇƲⱮƧE ƬEƦƖ Ɱƛ ƇƠƊƘE ⱮƖƬƬƖ ⱮE ⱮƖʟƛƊEƝƓE ӇƲⱮ 😂🔥🤸🏻","NAME ʟEƛƔE ʟE ƬƲ ƦƝƊƳƘE ƤƛƧƛƝƊ ƝƛƖ ƛƳƛ ⱮƦƘƠ 😏👋🏼","NAME ƓƦƖƁ Ɱƛ Ƙ ƁƛƇӇƳ ƓӇƛƦ ⱮE ƛƬƬƛ ʟE ƛƛ 😂🥲","NAME ƛƲƦƛƬƠ Ƙƛ ƘƛⱮ ƦƠƬƖ ƁƝƛƝƛ ӇƠƬƛ Ӈ ƬƠ NAME ƘƖ Ɱƛ ƳƛӇƛ ƘƳƲ ƇӇƲƊƦӇƖ 🤬🤣😭","NAME ƬEƦƖ Ɱƛ ƘƠ ƧEƝƛƤƛƬƖ ƧE ƇӇƲƊƔƛƊEƝƓE 🪖🖲️🔥","NAME ƬƦƳ ƓƝƊ ⱮE ƛEƧƛ ƁӇƛʟƛ ⱮƛƦƲƓƛ ƧƖƊӇƛ ⱮƠƲƝƬ EƔEƦEƧƬ ƤE ƦƲƘEƓƛ 💯🚀💔","NAME ƬEƦƖ Ɱƛƛ ƬƛƘʟƖ ӇEӇEӇE 💖💛💚","NAME ⱮƲJӇE ƝƲⱮƁEƦ ƘƖ ƘƳƛ ƵƛƦƲƦƛƬ\nⱮƛƖ ӇƲ EƘ ƤʟƲⱮƁEƦ 👨‍🔧\nJƛƁ ƇӇƠƊƝE Ƙƛ ⱮƛƝƝ ƘƦEƓƛ NAME ƘƖ Ɱƛƛ ƇƠƊ ƊƲƝƓƛ ƓӇƛƦ 😂🔧","NAME ƬEƦƳ Ɱƛƛ ƘƠ ƘƛƁƛƦ ƝƛƧEEƁ Ɲƛ ӇƠ ƦƝƊƳƘE 😑🖕🏽💔","NAME ʟƲƝ ƬE ƔƛJ 😂👏🏻✨","NAME ƬEƦƳ ƝƛƝƖ ƇӇƲƊ ƓƳƖ ƊӇƛⱮ ƊӇƛⱮ ƊӇƛⱮ 🥁🔊😍"]
TARGET_SLIDE_TEXTS = ["𝙉𝙔 𝙉𝙔 𝙉𝙔 𝙈𝙀 𝙆𝙐𝘾𝙃 𝙉𝙔 𝙅𝙉𝙏𝘼 𝘽BS 𝙀𝙔 {name} 𝙆𝙄 𝙈𝘼 𝙍𝙉𝘿𝙔 𝙀𝙔 🤣🔥", "𝙊𝙔𝙔 𝙔𝙍𝙍 𝙔𝙀 {name} 𝙆𝙄 𝙈𝘼 𝙍𝙊𝙅 𝙍𝙊𝙅 𝙂𝙊𝘽𝘼𝙍 𝙆𝙃𝘼𝙆𝙍 𝘼𝙋𝙉𝘼 𝘽𝙐𝙉𝘿 𝘿𝙀𝙏𝙄 𝙀𝙔 😑🖕🏿🔥😑🖕🏿🔥", "𝙊𝙔𝙔 {name} 𝙆𝙈𝙕𝙊𝙍 𝙏𝘼𝙏𝙏𝙀 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙎𝘼𝘽𝙎𝙀 𝙎𝙀 𝘽𝙃𝙄𝙆 𝙌 𝙈𝘼𝙉𝙂𝙏𝙄 𝙀𝙔", "𝙊𝙔𝙔 {name} 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝘽𝙐𝙉𝘿 𝙆𝘼𝙇𝘼 𝙌 𝙀𝙔 😑🔥🤣🖕🏿🔥", "𝙀𝙑𝙀𝙍𝙔𝙏𝙃𝙄𝙉𝙂 𝙄𝙎 𝙊𝙆 𝘽𝙐𝙏 {name} 𝙆𝙄 𝙈𝘼 𝘾𝙐𝘿𝙉𝘼 𝙄𝙎 𝙋𝙀𝙍𝙈𝘼𝙉𝙀𝙉𝙏 🤣🔥", "{name} 𝙏𝘼𝙏𝙏𝙀 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝙈𝙕𝙊𝙍 𝙍𝙉𝘿𝙔 𝙀𝙔 𝙔𝘼𝙆𝙄𝙉 𝙉𝙔 𝙀𝙔 𝙏𝙊 𝘼𝙋𝙉𝙀 𝙎𝘼𝘽 𝘽𝘼𝘼𝙋 𝙎𝙀 𝙋𝙐𝘾𝙃𝙇𝙀 😑🔥", "𝘼𝙉𝘿𝙔 𝙈𝘼𝙉𝘿𝙔 𝙎𝘼𝙉𝘿𝙔 {name} 𝙏𝘼𝙏𝙏𝙀 𝙆𝙄 𝙆𝙈𝙕𝙊𝙍 𝙈𝘼 𝙎𝙏𝙍𝙊𝙉𝙂𝙀𝙎𝙏 𝙍𝙉𝘿𝙔 😑🖕🏿🔥🤣", "𝙊𝙔 𝙈𝙀 𝙆𝙐𝘾𝙃 𝙉𝙔 𝙎𝙐𝙉𝙐𝙉𝙂𝘼 𝘽𝙎 𝙔𝙀 {name} 𝙆𝙄 𝙈𝘼 𝙈𝙀𝙍𝙄 𝙋𝙑𝙏. 𝙍𝙉𝘿𝙔 𝙀𝙔 😑🔥", "𝘾𝙃𝙄 𝙔𝙍𝙍 𝙀𝙔 {name} 𝙆𝙄 𝙈𝘼 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙎𝙀 𝘿𝙄𝙇𝘿𝙊 𝙉𝙄𝙆𝘼𝙇 𝙆𝙍 𝘼𝙋𝙉𝙀 𝘽𝙐𝙉𝘿 𝙈𝙀 𝘿𝘼𝙇 𝙇𝙀𝙏𝙄 𝙀𝙔 😑🔥", "𝙊𝙔𝙔 {name} 𝙏𝘼𝙏𝙏𝙀 𝙈𝙐𝙅𝙀 𝘽𝘼𝘼𝙋 𝘽𝙉𝘼 𝙇𝙀 𝙉𝙔 𝙏𝙊 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙍𝙉𝘿𝙔"]
KENG_TEMPLATES = [{"text": "NAME ⱮƎ ƬƎƦƖ ⱮƛƘƠ ƇӇƠƊƲƝƓƛ", "emoji": "🥱"}, {"text": "NAME ƇӇƲƤ ƦƝƊƳƘƎ", "emoji": "😂"}, {"text": "NAME ƲƬӇ ƦƝƊƖƘƎ ƁƛƇӇƎ", "emoji": "🍌"}, {"text": "NAME ƛƦE NAME JƛƖƧE ƘƲƬƬƠ ƘƠ ⱮƛƛƦ Ƙ HƲⱮ ƤƛƝƖ Ɣ ƝƛӇƖ ƤƲƇӇƬE ⱮƇ", "emoji": "🩷"},{"text": "NAME Ƙƛ ƁƛƛƤ ƛƛƳƛ", "emoji": "❔"},{"text": "NAME ƘƖ Ɱƛ Ƙƛ ƁƠƠƦ", "emoji": "🤪"},{"text": "ƛƦE NAME ƁӇƛƓ ƘEƧE ƦӇE ӇƠ ƓƛƦEEƁƠ", "emoji": "👻"},{"text": "NAME ƲƬӇƛƘ ƁƛƖƬӇƛƘ ʟƛƓƛ ⱮƇ", "emoji": "😹"},{"text": "NAME ƵƠƦ ʟƛƓƛ ƝƇ ƇƔƦ ʟE ⱮƇ", "emoji": "🤣"},{"text": "NAME ƇӇƛʟ JӇƲƘ ƦƝƊƘ", "emoji": "😎"}]
SPMNC_LONG = ["NAME ƲƬӇ ƤƛƖƦ ƤƘƊ ӇƲⱮƛƦE\n\n\n\n\n\n" * 40, "ƝƳ ƝƳ ⱮE ƘƲƇӇ ƝƳ JƛƝƬƛ ƁƧ NAME ƘƖ Ɱƛ ƦƝƊƳ EƳ\n\n\n\n\n\n" * 40, "NAME ƲƬӇ ƘE ƁƛƖƬӇ ƦƝƊƘ\n\n\n\n\n\n" * 40, "NAME ƬEƦƖ Ɱƛ ƘƖ ƇӇƲƬ ⱮE ƛƛƓ ʟƛƓƛ ƊƲƝƓƛ ⱮƇ\n\n\n\n\n\n" * 40,"NAME ƬEƦƖ ⱮƠⱮ ƦƝƊƳ\n\n\n\n\n\n" * 40,"NAME ƬEƦƖ Ɱƛ ƘƠ ƇӇƠƊƲƝ\n\n\n\n\n\n" * 40,"NAME JӇƛƬƲ ƧƛʟE ƁƛƛƤ ʟƠƓ ƧE ʟƛƊӇEƓƛ?\n\n\n\n\n\n" * 40]
SPMNC_SMALL = ["NAME ƲƬӇ ƤƛƖƦ ƤƘƊ ӇƲⱮƛƦE","ƝƳ ƝƳ ⱮE ƘƲƇӇ ƝƳ JƛƝƬƛ ƁƧ NAME ƘƖ Ɱƛ ƦƝƊƳ EƳ","NAME ƲƬӇ ƘE ƁƛƖƬӇ ƦƝƊƘ","NAME ƬEƦƖ Ɱƛ ƘƖ ƇӇƲƬ ⱮE ƛƛƓ ʟƛƓƛ ƊƲƝƓƛ ⱮƇ","NAME ƬEƦƖ ⱮƠⱮ ƦƝƊƳ","NAME ƬEƦƖ Ɱƛ ƘƠ ƇӇƠƊƲƝ","NAME JӇƛƬƲ ƧƛʟE ƁƛƛƤ ʟƠƓ ƧE ʟƛƊӇEƓƛ?"]
REPLY_MAFI_TEXTS = ["ƖƵƵƛƬ ƘƦƠ ƬƲⱮӇƛƦE ƁƛƛƤ ⱮƛƑƖƛ ƘƖ 😑🙌🏾","ƓƛƊƊӇƛ ƊƖƘӇƛ ƘӇƠƊ ƊƖƳƛ ƬEƦƖ Ɱƛƛ ƊƖƘӇƖ ƇӇƠƊ ƊƖƳƛ 🙊🤦🏾😂","ⱮƛƑƖƛ ƁƊⱮƠƧӇ ƧƤEƛƘƖƝƓ ƑƦƠⱮ ƬEƦƖ ⱮƘƁ🤦🏾☎️","ƇƲƊƝƛ ⱮƝƛ ӇƛƖ 😩🤟🏻","ƬEƦƖ Ɱƛƛ ƇƠƊ ƘE ⱮƛƦ ƊƲƝƓƛ 🤣🖕🏾","ƬEƦƖ Ɱƛƛ ƇƲƊ ƦӇƖ ӇƛƖ ƝƛƇӇƠ 👻🕺","ӇƳ ƇƠƬƲ 😉✌🏾","ƇƳƛ","ƑƛƧƬ ʟƖƘӇ","𝙌 ❓🤨","ƇƲƊ ƘE ⱮƦƓƳƛ ƘƳƛ 💀😹","ӇʟƔ ƤƓʟ ƁӇƛƓ ⱮƬ 🏃‍♂️💨","ⱮƛƑƖƛ ƇӇƠƊ ƦӇƛ ӇƛƖ 👻🔥","ƇƳƛ?","ƬEƦƖ Ɱƛƛ ❓","ƬEƦƖ ƁӇEƝ ⱮƛƦƊƲ ❓","ӇEʟƤ ӇEʟƤ ⱮƬ ƘƦ ƇƠƬƲ 😩👍🏾","ƤƲJƛ ƘƦ ƬEƦƛ ƁƛƛƤ ⱮƛƑƖƛ ƘƖ 🙏🏾🔥","ӇʟƔ ӇʟƔ ӇƛⱮʟƛ ӇƠƓƳƛ ƬEƦƖ ⱮƘƁ ⱮE 😱😂","ƬEƦƖ ƁƘƇ ⱮE ƁƖƓƁƠƧƧ 📺😆","ӇʟƔ ƦEƤʟƳ ƑƛƧƬ","ƑƛƧƬ ƬƳƤE ƘƦ ƊƛƦ ⱮƬ 😤⌨️","ӇEʟƤ ӇEʟƤ ƬEƦƖ Ɱƛƛ ƇӇƲƊ ƓƳƖ 😩","ⱮƛƑƖƛ ƛƁƁƲ ƤEʟ ƦӇE ӇƛƖ 👻💪","ӇƳ ƬEƦƖ Ɱƛƛ ⱮƦ ƓƳƖ ƘƳƛ 😶💔","ƛƔƔ ƬEƦƖ Ɱƛƛ ƘƠ ƤƠƠƘƖE ƁƝƛƘE ⱮƛƦƲƝƓƛ 🤣🎀","ƘƳƛ ❓😑","ƦƠ ⱮƬ 😂🤟🏻","ƧƠƦƬ ƝӇƖ ƘƦƲƝƓƛ ƇƲƊ ƬƲ ƁƖƝƛ ƦƲƘE 😹🖕🏾","ƬƛƘE ƳƠƲƦ ƬƖⱮE ƑƖƦ ƇƲƊ 😉✌🏾","ӇʟƔ ƘƲƬƖƳƛ ƘE ʟƦƘE 🐶😆","ӇʟƔ ӇʟƔ ⱮJƛ ƛƛƦӇƛ ƇƲƊƝE ⱮE 😜🔥","ⱮƛƑƖƛ ƓƝƊ ⱮƛƛƦ ƦӇE ӇƛƖ 👻","ӇƳ ƇƠƬƲ ƁӇƓ ⱮƬ ƦƝƊƳ ƘE 🔥😑👍🏾","ƁӇƛƓƝƛ ⱮƛƝƛ ӇƛƖ JƖ 🚫😎","ⱮƛƑƖƛ ƛƁƁƲ ƛƛƓƳE 🤣🩷🙌🏾","ƬEƦƖ Ɱƛƛ ⱮƛƦƘE ⱮJƊƲƦƖ ƘӇƬⱮ 👍🏾","ƘƳƛ ⱮƛƑƖƛ ƬEƦƛ ƁƛƛƤ ӇƛƖ 👻❓","ƘƳƛ ⱮƬʟƁ ƬEƦƖ Ɱƛƛ ⱮƛƑƖƛ ƝE ƇƠƊƖ 😹🖕🏾","ƬEƦƖ ƁӇEƝ ⱮƛƦƘE ƁӇƛƓ JƛƲƝƓƛ 🙋🏾🤪","ƬEƦƖ ƁӇEƝ ⱮƛƦƘE ⱮƛƑƖƛ ƁӇƛƓ ƓƳƛ 🤦🏾💔","ƁӇƛƓ 𝙌 ƦӇƛ ӇƛƖ ❓","ƬEƦƖ Ɱƛƛ ⱮƲⱮƁƛƖ ⱮE ƇƲƊEƓƖ 😌🩷🙌🏾","ƬƳƤE ƘƦ Ɲƛ ƛƁ ƬEƦE ƁƛƛƤ ƘE ƧƛⱮƝE ⁉️","ƘƦ ƬƳƤE ƬⱮƘƇ 😂🤟🏻","JʟƊƖ ƇƲƊ 🤢","ƁƖƝƛ ƦƲƘE ƬӇƲƘƛƖ ӇƠƓƖ ƬEƦƖ 😁😂","ƁӇƛƓEƓƛ ƬƠ ƇƠƊ ƘE ⱮƛƦƊƲƝƓƛ 😑🙌🏾","ƖƊӇƦ ƛJƛ ƇӇƠƬEƳ 👶🍼","ƁӇƛƓ ⱮƬ ƘƲƬƬƖ ƘE 🙊😂","ƬEƦƖ Ɱƛƛ ƘƠ ƁEƝ10 ⱮE ƇƠƊƲƝƓƛ 👽😱","ƖƵƵƛƬ ƘƦEƓƛ ƛƛJƧE ⱮƛƑƖƛ ƛƁƁƲ ƘƖ 😂🤟🏻","ƬEƦƖ ƁӇEƝ ƘƖ ƤƠƠƘƖE ƓƔƝƊ ⱮE ʟƲƝ 🎀","ƁӇƛƓ ⱮƬ ƁEƬE 😑🙌🏾","ƖƊӇƦ ƛJƛ ʟƛƊʟE 😉❤️","ƬEƦƖ ƓEƝƊ ⱮE 100 ӇƛƬӇ 💯🔥","ƘƦ ƛƁ ӇƛƔƛƁƛƛƵƖ?","ʟE ƛƛƓƳƛ ƬEƦƛ ƁƛƛƤ ⱮƛƑƖƛ 👻👑","ƁӇƛƓƝE ƧE ƘƲƇӇ ƝӇƖ ӇƠƓƛ 🐕❌","ƁӇƛƓ ƁӇƛƓ ƬⱮƘƇ 😑😹","ƁӇƛƓƛ ƁӇƛƓƛ ƘE ⱮƛƦƲƝƓƛ 🤣🩷🙌🏾","ƁƝ ƛƁ ƑƳƬƦ 🤦🏾😎😂","ƘƦ Ɲƛ ƑƳƬ 😁🔥","ƁӇƛƓEƓƛ ❓","ƁӇƛƓ JʟƊƖ 🐕🏳️‍🌈","ӇʟƔ ƇƲƊƓƳƖ ƘƳƛ 💀😹","ⱮƛƑƖƛ ƛƛƓƳƛ 👻🔥","ƬEƦE ƁƛƛƤ ⱮƛƑƖƛ ƘƖ EƝƬƦƳ 👻😂","ƦEⱮEⱮƁEƦ ƬӇE ƓƠƊ ƘEƝƓ ⱮƛƑƖƛ 👻👑"]

dp = Dispatcher()

async def safe_reply(message: types.Message, text: str, **kwargs):
    """Safely replies to a message, catching execution errors."""
    try:
        await message.reply(text, **kwargs)
    except Exception as e:
        print(f"{RED}[ERROR] Send Message failed: {e}{RESET}")

async def get_target_info(message: types.Message, command_arg: str = None):
    """Extracts target user ID and Name from replies, mentions, or arguments."""
    uid, name = None, None
    if message.reply_to_message:
        user = message.reply_to_message.from_user
        uid, name = user.id, user.first_name
    elif message.entities:
        for ent in message.entities:
            if ent.type == 'text_mention' and ent.user:
                uid, name = ent.user.id, ent.user.first_name
                break
            if ent.type == 'mention' and message.text:
                uname = message.text[ent.offset + 1: ent.offset + ent.length].lower()
                if uname in username_to_id:
                    uid = username_to_id[uname]
                    name = user_names.get(uid, uname)
                    break
    elif command_arg:
        arg = command_arg.strip()
        if arg.isdigit():
            uid = int(arg)
            name = user_names.get(uid, "User")
        elif arg.startswith('@'):
            uname = arg[1:].lower()
            if uname in username_to_id:
                uid = username_to_id[uname]
                name = user_names.get(uid, uname)
                
    if uid and name:
        user_names[uid] = name
        save_db()
    return uid, name

def get_active_groups_info():
    """Aggregates all active tasks to list busy groups."""
    active_chats = set()
    for task_dict in [group_tasks, keng_tasks, spmnc_tasks, spm_loop_tasks, rspm_tasks, pfp_tasks, sticker_spm_tasks, gif_spm_tasks, media_spm_tasks, voice_spm_tasks]:
        for key, val in task_dict.items():
            if val: active_chats.add(key)
    for key in swipe_mode:
        active_chats.add(key)
    return list(active_chats)


async def nc_loop_worker(bot: Bot, chat_id: int, name: str, task_id: str):
    while group_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 150) / 1000.0
            base_text = f"{name} {random.choice(RAID_TEXTS)}"
            emoji_block = random.choice(NCEMO_EMOJIS)
            
            base_len = len(list(base_text))
            emoji_len = len(list(emoji_block))
            
            if base_len < 120:
                max_repeats = (125 - base_len - 2) // emoji_len
                frame_to_set = base_text + "  " + (emoji_block * max_repeats)
            else:
                frame_to_set = base_text
                
            await bot.set_chat_title(chat_id, frame_to_set[:125])
            print(f"{GREEN}[NC] Updated title for {chat_id} by bot {bot.id}{RESET}")
            await asyncio.sleep(delay)
        except TelegramRetryAfter as e:
            print(f"{RED}[NC] Rate Limit Hit: Sleep {e.retry_after}s{RESET}")
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(1)

async def ncemo_loop_worker(bot: Bot, chat_id: int, base_text: str, task_id: str):
    while group_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 150) / 1000.0
            emoji_block = random.choice(NCEMO_EMOJIS) + random.choice(NCEMO_EMOJIS)
            base_len = len(list(base_text))
            emoji_len = len(list(emoji_block))
            max_repeats = max(1, (125 - base_len) // emoji_len)
            dynamic_gap = " " * random.randint(1, 3)
            
            frame_to_set = base_text + dynamic_gap + (emoji_block * max_repeats)
            await bot.set_chat_title(chat_id, frame_to_set[:125])
            await asyncio.sleep(delay)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(1)

async def keng_loop_worker(bot: Bot, chat_id: int, name: str, task_id: str):
    while keng_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 150) / 1000.0
            template = random.choice(KENG_TEMPLATES)
            base_text = template["text"].replace("NAME", name)
            emoji_block = template["emoji"]
            base_len = len(list(base_text))
            emoji_len = len(list(emoji_block))
            max_repeats = max(1, (125 - base_len) // emoji_len)
            dynamic_gap = " " * random.randint(1, 3)
            frame_to_set = base_text + dynamic_gap + (emoji_block * max_repeats)
            await bot.set_chat_title(chat_id, frame_to_set)
            await asyncio.sleep(delay)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(1)

async def spmnc_worker(bot: Bot, chat_id: int, name: str, task_id: str):
    last_msg_time = 0
    while spmnc_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 100) / 1000.0
            long_raw = random.choice(SPMNC_LONG).replace("NAME", name)
            small_raw = random.choice(SPMNC_SMALL).replace("NAME", name)
            random_emoji = random.choice(NCEMO_EMOJIS)
            title_text = f"{random_emoji} {small_raw} {random_emoji}"
            try:
                await bot.set_chat_title(chat_id, title_text)
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 0.1)
                continue
            except Exception:
                pass
            await asyncio.sleep(delay)
            if time.time() - last_msg_time > 7.0:
                try:
                    await bot.send_message(chat_id, long_raw)
                    last_msg_time = time.time()
                except Exception:
                    pass
        except Exception:
            await asyncio.sleep(1)

async def spm_sender(bot: Bot, chat_id: int, msg_id: int, text: str, tasks_dict, task_id_obj_key, task_id: str):
    while task_id in tasks_dict.get(task_id_obj_key, []):
        try:
            d = spm_delays.get(chat_id, 900) / 1000.0
            await bot.send_message(chat_id, text, reply_to_message_id=msg_id, disable_web_page_preview=True)
            print(f"{GREEN}[SPM] Message sent by bot {bot.id}{RESET}")
            await asyncio.sleep(d)
        except TelegramRetryAfter as e:
            print(f"{RED}[SPM] Rate limit: Sleep {e.retry_after}s{RESET}")
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception as e:
            print(f"{RED}[SPM] Error: {e}{RESET}")
            await asyncio.sleep(1.5)

async def rspm_sender(bot: Bot, chat_id: int, name: str, tasks_dict, task_id: str):
    while task_id in tasks_dict.get(chat_id, []):
        try:
            d = rspm_delays.get(chat_id, 900) / 1000.0
            base = f"{name} {random.choice(RAID_TEXTS)}"
            emoji = random.choice(NCEMO_EMOJIS)
            
            chunk = f"{base} {emoji}\n\n\n\n\n\n\n\n\n\n"
            msg_text = ""
            while len(msg_text) + len(chunk) < 4000:
                msg_text += chunk
                
            await bot.send_message(chat_id, msg_text, disable_web_page_preview=True)
            print(f"{GREEN}[RSPM] Heavy Raid Spam sent by {bot.id}{RESET}")
            await asyncio.sleep(d)
        except TelegramRetryAfter as e:
            print(f"{RED}[RSPM] Rate Limit Hit: Sleep {e.retry_after}s{RESET}")
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception as e:
            print(f"{RED}[RSPM] Error: {e}{RESET}")
            await asyncio.sleep(1.5)

async def media_spm_sender(bot: Bot, chat_id: int, media_type: str, file_id: str, tasks_dict, task_id: str):
    while task_id in tasks_dict.get(chat_id, []):
        try:
            d = spm_delays.get(chat_id, 900) / 1000.0
            if media_type == "sticker": await bot.send_sticker(chat_id, file_id)
            elif media_type == "gif": await bot.send_animation(chat_id, file_id)
            elif media_type == "photo": await bot.send_photo(chat_id, file_id)
            elif media_type == "video": await bot.send_video(chat_id, file_id)
            elif media_type == "voice": await bot.send_voice(chat_id, file_id)
            print(f"{GREEN}[MEDIA] Sent {media_type} via {bot.id}{RESET}")
            await asyncio.sleep(d)
        except Exception:
            await asyncio.sleep(3)

async def pfp_loop_worker(bot: Bot, chat_id: int, task_id: str):
    while task_id in pfp_tasks.get(chat_id, []):
        try:
            d = pfp_delays.get(chat_id, 900) / 1000.0
            folder = os.path.join(os.path.dirname(__file__), 'downloads', str(chat_id))
            if not os.path.exists(folder):
                await asyncio.sleep(5)
                continue
            files = [f for f in os.listdir(folder) if f.endswith('.jpg')]
            if not files:
                await asyncio.sleep(5)
                continue
            pic = random.choice(files)
            pic_path = os.path.join(folder, pic)
            await bot.set_chat_photo(chat_id, FSInputFile(pic_path))
            print(f"{GREEN}[PFP] Updated group PFP by {bot.id}{RESET}")
            await asyncio.sleep(d)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(2)

def get_selector_keyboard(task_id: str):
    """Generates the inline keyboard for Bot Selection Menus."""
    menu = active_menus.get(task_id)
    if not menu: return None
    sel = menu['selected']
    keyboard = []
    row = []
    for i, uname in enumerate(bot_usernames):
        check = "✅" if i in sel else "❌"
        row.append(InlineKeyboardButton(text=f"{check} {uname}", callback_data=f"tk_{task_id}_tgl_{i}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row: keyboard.append(row)
    keyboard.append([
        InlineKeyboardButton(text=font("🔘 Select All"), callback_data=f"tk_{task_id}_all"),
        InlineKeyboardButton(text=font("⚪️ None"), callback_data=f"tk_{task_id}_none")
    ])
    keyboard.append([InlineKeyboardButton(text=font("🚀 START LAUNCH"), callback_data=f"tk_{task_id}_start")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def is_sudo(user_id):
    return user_id in SUDO_USERS

def is_owner(user_id):
    return user_id == OWNER_ID

@dp.message(Command("startpfp", prefix="/!"))
async def cmd_startpfp(message: types.Message, bot: Bot):
    """Owner can send this with a photo to trigger the 'Start' template."""
    if not is_owner(message.from_user.id): return
    if not message.photo:
        return await message.reply(font("⚠️ Please send this command as a caption to a photo."))
    
    await cmd_start(message, bot)

@dp.message(Command("start", prefix="/!"))
async def cmd_start(message: types.Message, bot: Bot):

    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return

    owner_mention = f"[{user_names.get(OWNER_ID, 'Owner')}](tg://user?id={OWNER_ID})"
    user_mention = f"[{message.from_user.first_name}](tg://user?id={message.from_user.id})"
    
    text = font(f"Hello {user_mention}!\nI'm an advanced bot created by mafi handled by {owner_mention}.\nHow can I help you?")
    
    # Inline Menu
    buttons = [
        [InlineKeyboardButton(text=font("👤 Owner"), url=f"tg://user?id={OWNER_ID}")],
        [InlineKeyboardButton(text=font("ℹ️ About"), callback_data="start_about")],
        [
            InlineKeyboardButton(text=font("📜 Commands"), callback_data="start_restricted"),
            InlineKeyboardButton(text=font("⚙️ Settings"), callback_data="start_restricted")
        ]
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    if message.photo: # If triggered via !startpfp
        await message.answer_photo(message.photo[-1].file_id, caption=text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    else:
        await message.answer(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("help", prefix="!/"))
async def cmd_help(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    help_text = f"""{font("SWRAJ ")}❤️‍🔥

🤍 {font("NC (Name Change)")}
• `!nc <name>` : {font("Raid Text Name Change")}
• `!ncemo <text>` : {font("Emoji Name Change")}
• `!kengnc <name>` : {font("KENG Name Change")}
• `!spmnc <text>` : {font("Lightning Text+NC Spam")}
• `!dnc` : {font("Stop Raid Name Change")}
• `!dncemo` : {font("Stop Emoji Name Change")}
• `!dkengnc` : {font("Stop KENG Name Change")}
• `!dspmnc` : {font("Stop SPMNC")}
• `!delaync <ms>` : {font("Name Change Delay")}

📸 {font("PFP & MEDIA SPAM")}
• `!save` (reply) : {font("Save Group PFP")}
• `!del` (reply) : {font("Delete Group PFP")}
• `!gsave` (reply) : {font("Save Global PFP")}
• `!gpfp` : {font("Global PFP Update")}
• `!delallmedia` : {font("Delete All Media Folders")}
• `!pfp` : {font("PFP Menu")}
• `!dpfp` : {font("Stop PFP")}
• `!delaypfp <ms>` : {font("PFP Delay")}
• `!stickerspm` (reply) : {font("Sticker Spam")}
• `!dstickerspm` : {font("Stop Sticker Spam")}
• `!gifspm` (reply) : {font("GIF Spam")}
• `!dgifspm` : {font("Stop GIF Spam")}
• `!mediaspm` (reply) : {font("Photo/Video Spam")}
• `!dmediaspm` : {font("Stop Media Spam")}
• `!voicespm` (reply) : {font("Voice Spam")}
• `!dvoicespm` : {font("Stop Voice Spam")}

💦 {font("SLIDE & SPAM")}
• `!targetslide <name>` (reply/tag) : {font("Target Slide Mode")}
• `!dtargetslide` : {font("Stop Target Slide")}
• `!slidespam <text>` (reply) : {font("Target Lock Spam")}
• `!dslidespam` : {font("Stop Target Lock")}
• `!spm <text>` : {font("Spam")}
• `!dspm` : {font("Stop Spam")}
• `!rspm <name>` : {font("Raid Text Spam")}
• `!drspm` : {font("Stop Raid Spam")}
• `!dallspm` : {font("Stop All Spams")}
• `!delaygcspm <ms>` : {font("Spam Delay")}
• `!delayrspm <ms>` : {font("Raid Spam Delay")}

🥱 {font("REPLY MAFI, REACT & SWIPE")}
• `!replymafi` (reply/tag) : {font("Auto Insult Reply")}
• `!dreplymafi` (reply/tag) : {font("Stop Auto Reply")}
• `!react <emoji>` (reply) : {font("Auto Emoji React")}
• `!dreact` (reply) : {font("Stop Auto React")}
• `!swipe <name>` : {font("Auto Name Replace")}
• `!dswipe` : {font("Stop Name Replace")}

🤫 {font("MUTE & ADMIN")}
• `!mute` (reply/tag) : {font("Mute User")}
• `!unmute` (reply/tag) : {font("Unmute User")}
• `!mutelist` : {font("Muted Users List")}
• `!promoteall` : {font("Promote All Users")}
• `!promoteallbots` : {font("Promote All Bots")}
• `!botpfp` (reply) : {font("Bot Profile Config (View)")}
• `!addsudo` (reply/tag) : {font("Add Sudo User")}
• `!delsudo` (reply/tag) : {font("Remove Sudo")}
• `!listsudo` : {font("Sudo Users List")}

😆 {font("MISCELLANEOUS")}
• `!dall` : {font("Stop All Tasks")}
• `!o` : {font("Optimize & Clear Cache")}
• `!activebots` : {font("Active Bots Status")}
• `!leave` : {font("All Bots Leave Group")}
• `!missingbots` : {font("Check Missing Bots")}
• `!getallactivelinks` : {font("Get Group Links")}
• `!status` : {font("View Active Groups & Stats")}
• `!uptime` : {font("Check Bot Uptime")}
• `!on` : {font("Check Online Status")}
• `!ping` : {font("Bot Ping Status")}
"""
    await safe_reply(message, help_text, parse_mode=ParseMode.MARKDOWN)

@dp.callback_query(F.data.startswith("start_"))
async def start_callback_handler(query: types.CallbackQuery):
    if query.data == "start_about":
        owner_acc = f"[{user_names.get(OWNER_ID, 'Owner')}](tg://user?id={OWNER_ID})"
        about_text = font(f"I am a bot created by {owner_acc}. I am one of the soldiers of my owner.")
        await query.message.answer(about_text, parse_mode=ParseMode.MARKDOWN)
        await query.answer()
        
    elif query.data == "start_restricted":
        if query.from_user.id in SUDO_USERS:
            await query.answer(font("✅ Access Granted. Use !help to see commands."), show_alert=True)
        else:
            await query.answer(font("⚠️ Ask owner to give you access ❤️"), show_alert=True)

@dp.message(Command("activebots", prefix="!"))
async def cmd_activebots(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    text = font("❓ Active Bots:\n\n") + "\n".join(f"• @{u}" for u in bot_usernames) + font(f"\n\n✅ Total Bots: {len(bots)}")
    await safe_reply(message, text, parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("missingbots", prefix="!"))
async def cmd_missingbots(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    missing = []
    for i, b in enumerate(bots):
        try:
            member = await b.get_chat_member(message.chat.id, b.id)
            if member.status in ['left', 'kicked', 'banned']: missing.append(bot_usernames[i])
        except Exception:
            missing.append(bot_usernames[i])
    if not missing:
        return await safe_reply(message, font("✅ All bots are already in this group!"))
    await safe_reply(message, font("🕵️‍♂️ **Missing Bots:**\n\n") + "\n".join(f"• @{u}" for u in missing), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("leave", prefix="!"))
async def cmd_leave(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    await safe_reply(message, font("👋 All bots are leaving this group!"))
    for b in bots:
        try:
            await b.leave_chat(message.chat.id)
        except Exception: pass

@dp.message(Command("ping", prefix="!"))
async def cmd_ping(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    await safe_reply(message, font(f"🏓 Pong! ✅ {random.randint(30, 90)} ms"))

@dp.message(Command("myid", prefix="!"))
async def cmd_myid(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    await safe_reply(message, font(f"🆔 Your ID: `{message.from_user.id}`"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("o", prefix="!"))
async def cmd_optimize(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    save_db()
    await safe_reply(message, font("✨ System optimized and Database saved."))

@dp.message(Command("on", prefix="!"))
async def cmd_on(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    await safe_reply(message, font("🟢 BOT IS ONLINE AND READY"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("uptime", prefix="!"))
async def cmd_uptime(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    await safe_reply(message, font(f"⏱️ **UPTIME:** {get_uptime()}"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("status", prefix="!"))
async def cmd_status(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    active = get_active_groups_info()
    txt = font(f"📊 **BOT STATUS**\n\n⏱️ **Uptime:** {get_uptime()}\n🌐 **Online Bots:** {len(bots)}\n🔥 **Active Groups ({len(active)}):**\n")
    for id in active:
        txt += f"• `{id}`\n"
    await safe_reply(message, txt, parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dall", prefix="!"))
async def cmd_stop_all(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_owner(message.from_user.id): return await safe_reply(message, font("❌ Only OWNER can do this."))
    
    
    group_tasks.clear()
    keng_tasks.clear()
    spmnc_tasks.clear()
    slidespam_tasks.clear()
    targetslide_targets.clear()
    spm_loop_tasks.clear()
    rspm_tasks.clear()
    sticker_spm_tasks.clear()
    gif_spm_tasks.clear()
    media_spm_tasks.clear()
    voice_spm_tasks.clear()
    pfp_tasks.clear()
    swipe_mode.clear()
    reply_mafi_targets.clear()
    react_targets.clear()
    
    save_db()
    await safe_reply(message, font("🛑 All operations have been terminated globally."))

@dp.message(Command("nc", prefix="!"))
async def cmd_nc(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!nc <name>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in group_tasks: group_tasks[chat_id] = {}
    for b in bots:
        task_id = str(uuid.uuid4())
        group_tasks[chat_id][b.id] = task_id
        asyncio.create_task(nc_loop_worker(b, chat_id, command.args.strip(), task_id))
    await safe_reply(message, font(f"🔄 Raid Text NC loop started with Name: `{command.args.strip()}`!"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dnc", prefix="!"))
async def cmd_stop_nc(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if stop_task_group(group_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Raid Text NC loop stopped."))

@dp.message(Command("ncemo", prefix="!"))
async def cmd_ncemo(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!ncemo <text>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in group_tasks: group_tasks[chat_id] = {}
    for b in bots:
        task_id = str(uuid.uuid4())
        group_tasks[chat_id][b.id] = task_id
        asyncio.create_task(ncemo_loop_worker(b, chat_id, command.args.strip(), task_id))
    await safe_reply(message, font("🔄 Emoji NC loop started!"))

@dp.message(Command("dncemo", prefix="!"))
async def cmd_stop_ncemo(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if stop_task_group(group_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Emoji NC loop stopped."))

@dp.message(Command("kengnc", prefix="!"))
async def cmd_kengnc(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!kengnc <name>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in keng_tasks: keng_tasks[chat_id] = {}
    for b in bots:
        task_id = str(uuid.uuid4())
        keng_tasks[chat_id][b.id] = task_id
        asyncio.create_task(keng_loop_worker(b, chat_id, command.args.strip(), task_id))
    await safe_reply(message, font(f"🔺 KENG Name Change loop started for `{command.args.strip()}`!"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dkengnc", prefix="!"))
async def cmd_stop_kengnc(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if stop_task_group(keng_tasks, message.chat.id):
        await safe_reply(message, font("🛑 KENG NC loop stopped."))

@dp.message(Command("spmnc", prefix="!"))
async def cmd_spmnc(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!spmnc <text>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in spmnc_tasks: spmnc_tasks[chat_id] = {}
    for b in bots:
        task_id = str(uuid.uuid4())
        spmnc_tasks[chat_id][b.id] = task_id
        asyncio.create_task(spmnc_worker(b, chat_id, command.args.strip(), task_id))
    await safe_reply(message, font(f"⚡ SPMNC dual-loop started for `{command.args.strip()}`!"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dspmnc", prefix="!"))
async def cmd_stop_spmnc(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if stop_task_group(spmnc_tasks, message.chat.id):
        await safe_reply(message, font("🛑 SPMNC loop stopped."))

@dp.message(Command("delaync", prefix="!"))
async def cmd_delaync(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        nc_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font(f"✅ Name Change delay set to `{val}` ms for this group."), parse_mode=ParseMode.MARKDOWN)
    except Exception:
        await safe_reply(message, font("❌ Invalid number."))

@dp.message(Command("save", prefix="!"))
async def cmd_save(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to a photo with `!save`"), parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    photo = message.reply_to_message.photo[-1]
    folder = os.path.join(os.path.dirname(__file__), 'downloads', str(chat_id))
    os.makedirs(folder, exist_ok=True)
    await bot.download(photo, destination=os.path.join(folder, f"{photo.file_unique_id}.jpg"))
    await safe_reply(message, font("📸 Photo saved locally for this group!"))

@dp.message(Command("del", prefix="!"))
async def cmd_del(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to the saved photo with `!del`"), parse_mode=ParseMode.MARKDOWN)
    uid = message.reply_to_message.photo[-1].file_unique_id
    target = os.path.join(os.path.dirname(__file__), 'downloads', str(message.chat.id), f"{uid}.jpg")
    if os.path.exists(target):
        os.remove(target)
        await safe_reply(message, font("🗑 Photo deleted from this group's storage!"))
    else:
        await safe_reply(message, font("⚠️ This photo is not in the storage."))

@dp.message(Command("gsave", prefix="!"))
async def cmd_gsave(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to a photo with `!gsave`"), parse_mode=ParseMode.MARKDOWN)
    photo = message.reply_to_message.photo[-1]
    await bot.download(photo, destination=os.path.join(global_storage, f"{photo.file_unique_id}.jpg"))
    await safe_reply(message, font("🌍 Photo saved to GLOBAL storage!"))

@dp.message(Command("delgpfp", prefix="!"))
async def cmd_delgpfp(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to the saved photo with `!delgpfp`"), parse_mode=ParseMode.MARKDOWN)
    uid = message.reply_to_message.photo[-1].file_unique_id
    target = os.path.join(global_storage, f"{uid}.jpg")
    if os.path.exists(target):
        os.remove(target)
        await safe_reply(message, font("🗑 Photo deleted from GLOBAL storage!"))
    else:
        await safe_reply(message, font("⚠️ This photo is not in the Global storage."))

@dp.message(Command("delallmedia", prefix="!"))
async def cmd_delallmedia(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_owner(message.from_user.id): return await safe_reply(message, font("❌ Only OWNER can do this."))
    dldir = os.path.join(os.path.dirname(__file__), 'downloads')
    if os.path.exists(dldir):
        shutil.rmtree(dldir)
        os.makedirs(global_storage, exist_ok=True)
        await safe_reply(message, font("💥 All saved media (global and groups) has been deleted!"))
    else:
        await safe_reply(message, font("⚠️ No media folder found."))

@dp.message(Command("gpfp", prefix="!"))
async def cmd_gpfp(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    files = [f for f in os.listdir(global_storage) if f.endswith('.jpg')]
    if not files: return await safe_reply(message, font("⚠️ No photos in GLOBAL storage. Use `!gsave` first."), parse_mode=ParseMode.MARKDOWN)
    info_msg = await message.reply(font("🌍 Updating ALL group PFPs globally..."), parse_mode=ParseMode.MARKDOWN)
    success = 0
    for cid in known_chats:
        if cid > 0: continue
        pic = random.choice(files)
        for b in bots:
            try:
                await b.set_chat_photo(cid, FSInputFile(os.path.join(global_storage, pic)))
                success += 1
                break
            except Exception: pass
    await bot.edit_message_text(font(f"✅ Global PFP update complete! Changed in {success} groups."), chat_id=message.chat.id, message_id=info_msg.message_id, parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("pfp", prefix="!"))
async def cmd_pfp(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    folder = os.path.join(os.path.dirname(__file__), 'downloads', str(message.chat.id))
    if not os.path.exists(folder) or not [f for f in os.listdir(folder) if f.endswith('.jpg')]:
        return await safe_reply(message, font("⚠️ No photos saved for this group. Use `!save` first."), parse_mode=ParseMode.MARKDOWN)
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "pfp", "type": "", "chat_id": message.chat.id, "payload": True, "selected": set()}
    await message.reply(font("📸 **PFP LOOP MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("stickerspm", prefix="!"))
async def cmd_stickerspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message or not message.reply_to_message.sticker:
        return await safe_reply(message, font("⚠️ Reply to a sticker with `!stickerspm`"), parse_mode=ParseMode.MARKDOWN)
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "stickerspm", "type": "", "chat_id": message.chat.id, "payload": message.reply_to_message.sticker.file_id, "selected": set()}
    await message.reply(font("🎭 **STICKER SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("gifspm", prefix="!"))
async def cmd_gifspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message or not message.reply_to_message.animation:
        return await safe_reply(message, font("⚠️ Reply to a GIF with `!gifspm`"), parse_mode=ParseMode.MARKDOWN)
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "gifspm", "type": "", "chat_id": message.chat.id, "payload": message.reply_to_message.animation.file_id, "selected": set()}
    await message.reply(font("🎥 **GIF SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("mediaspm", prefix="!"))
async def cmd_mediaspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    rm = message.reply_to_message
    if not rm or not (rm.photo or rm.video):
        return await safe_reply(message, font("⚠️ Reply to a photo or video with `!mediaspm`"), parse_mode=ParseMode.MARKDOWN)
    file_id = rm.photo[-1].file_id if rm.photo else rm.video.file_id
    mtype = "photo" if rm.photo else "video"
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "mediaspm", "type": mtype, "chat_id": message.chat.id, "payload": file_id, "selected": set()}
    await message.reply(font("🖼️ **MEDIA SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("voicespm", prefix="!"))
async def cmd_voicespm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message or not message.reply_to_message.voice:
        return await safe_reply(message, font("⚠️ Reply to a voice note with `!voicespm`"), parse_mode=ParseMode.MARKDOWN)
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "voicespm", "type": "", "chat_id": message.chat.id, "payload": message.reply_to_message.voice.file_id, "selected": set()}
    await message.reply(font("🎤 **VOICE SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dpfp", prefix="!"))
async def cmd_dpfp(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in pfp_tasks: del pfp_tasks[message.chat.id]; await safe_reply(message, font("🛑 PFP loops stopped."))

@dp.message(Command("dstickerspm", prefix="!"))
async def cmd_dstickerspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in sticker_spm_tasks: del sticker_spm_tasks[message.chat.id]; await safe_reply(message, font("🛑 Sticker SPM stopped."))

@dp.message(Command("dgifspm", prefix="!"))
async def cmd_dgifspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in gif_spm_tasks: del gif_spm_tasks[message.chat.id]; await safe_reply(message, font("🛑 GIF SPM stopped."))

@dp.message(Command("dmediaspm", prefix="!"))
async def cmd_dmediaspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in media_spm_tasks: del media_spm_tasks[message.chat.id]; await safe_reply(message, font("🛑 Media SPM stopped."))

@dp.message(Command("dvoicespm", prefix="!"))
async def cmd_dvoicespm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in voice_spm_tasks: del voice_spm_tasks[message.chat.id]; await safe_reply(message, font("🛑 Voice SPM stopped."))

@dp.message(Command("delaypfp", prefix="!"))
async def cmd_delaypfp(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        pfp_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font("✅ PFP delay set."))
    except Exception: pass

@dp.message(Command("delaygcspm", prefix="!"))
async def cmd_delaygcspm(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        spm_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font("✅ SPM delay set."))
    except Exception: pass

@dp.message(Command("targetslide", prefix="!"))
async def cmd_targetslide(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, name = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply to a message or tag a user"), parse_mode=ParseMode.MARKDOWN)
    
    targetslide_targets[uid] = name 
    save_db()
    await safe_reply(message, font(f"🎯 Target Slide locked onto user [{name}](tg://user?id={uid})!"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dtargetslide", prefix="!"))
async def cmd_dtargetslide(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply to a message or tag a user"), parse_mode=ParseMode.MARKDOWN)
    
    if uid in targetslide_targets: 
        del targetslide_targets[uid]
        save_db()
    await safe_reply(message, font("🛑 Target Slide loop stopped for user."))

@dp.message(Command("slidespam", prefix="!"))
async def cmd_slidespam(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message: return await safe_reply(message, font("⚠️ Reply to a message"), parse_mode=ParseMode.MARKDOWN)
    uid = message.reply_to_message.from_user.id
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!slidespam <text>`", parse_mode=ParseMode.MARKDOWN)
    if uid not in slidespam_tasks: slidespam_tasks[uid] = []
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        slidespam_tasks[uid].append(task_id)
        asyncio.create_task(delayed_task(i * 0.15, spm_sender(b, message.chat.id, message.reply_to_message.message_id, command.args, spm_delays, slidespam_tasks, uid, task_id)))
    await safe_reply(message, font("💥 SlideSpam locked on message!"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dslidespam", prefix="!"))
async def cmd_dslidespam(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not message.reply_to_message: return await safe_reply(message, font("⚠️ Reply to a message"), parse_mode=ParseMode.MARKDOWN)
    uid = message.reply_to_message.from_user.id
    if uid in slidespam_tasks: del slidespam_tasks[uid]
    await safe_reply(message, font("🛑 SlideSpam loop stopped."))

@dp.message(Command("spm", prefix="!"))
async def cmd_spm(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!spm <text>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in spm_loop_tasks: spm_loop_tasks[chat_id] = []
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        spm_loop_tasks[chat_id].append(task_id)
        asyncio.create_task(delayed_task(i * 0.15, spm_sender(b, chat_id, None, command.args, spm_delays, spm_loop_tasks, chat_id, task_id)))
    await safe_reply(message, font("✅ SPM loop started."), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dspm", prefix="!"))
async def cmd_dspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in spm_loop_tasks: del spm_loop_tasks[message.chat.id]
    await safe_reply(message, font("🛑 SPM loops stopped in this chat."))

@dp.message(Command("rspm", prefix="!"))
async def cmd_rspm(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!rspm <name>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in rspm_tasks: rspm_tasks[chat_id] = []
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        rspm_tasks[chat_id].append(task_id)
        asyncio.create_task(delayed_task(i * 0.15, rspm_sender(b, chat_id, command.args.strip(), rspm_tasks, task_id)))
    await safe_reply(message, font(f"🔥 RSPM (Raid Spam) loop started for `{command.args.strip()}`!"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("drspm", prefix="!"))
async def cmd_drspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in rspm_tasks: del rspm_tasks[message.chat.id]
    await safe_reply(message, font("🛑 RSPM loops stopped in this chat."))

@dp.message(Command("delayrspm", prefix="!"))
async def cmd_delayrspm(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        rspm_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font("✅ RSPM delay set."))
    except Exception: pass

@dp.message(Command("dallspm", prefix="!"))
async def cmd_dallspm(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    spm_loop_tasks.clear()
    rspm_tasks.clear()
    await safe_reply(message, font("🛑 All SPM loops stopped (globally)."))

@dp.message(Command("swipe", prefix="!"))
async def cmd_swipe(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`!swipe <name>`", parse_mode=ParseMode.MARKDOWN)
    swipe_mode[message.chat.id] = command.args.strip()
    await safe_reply(message, font("⚡ Swipe Mode ON"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("dswipe", prefix="!"))
async def cmd_dswipe(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.chat.id in swipe_mode: del swipe_mode[message.chat.id]
    await safe_reply(message, font("🛑 Swipe Mode stopped."))

@dp.message(Command("replymafi", prefix="!"))
async def cmd_replymafi(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply or tag a user"), parse_mode=ParseMode.MARKDOWN)
    reply_mafi_targets.add(uid)
    save_db()
    await safe_reply(message, font("💬 ReplyMafi enabled for this user."))

@dp.message(Command("dreplymafi", prefix="!"))
async def cmd_dreplymafi(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply or tag a user"), parse_mode=ParseMode.MARKDOWN)
    if uid in reply_mafi_targets: 
        reply_mafi_targets.remove(uid)
        save_db()
    await safe_reply(message, font("🛑 ReplyMafi stopped for this user."))

@dp.message(Command("react", prefix="!/"))
async def cmd_react(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    
    if not message.reply_to_message:
        return await safe_reply(message, font("⚠️ Please reply to the user you want to auto-react to!"))
    
    uid = message.reply_to_message.from_user.id
    name = message.reply_to_message.from_user.first_name
    emoji = command.args.strip() if command.args else ""
    
    if emoji not in VALID_REACTS:
        allowed = ", ".join(VALID_REACTS)
        return await safe_reply(message, font(f"❌ Invalid emoji! Please use one of the allowed emojis:\n{allowed}"))
        
    react_targets[uid] = emoji
    save_db()
    await safe_reply(message, font(f"✅ Auto-react mode started for {name} with emoji {emoji}!"))

@dp.message(Command("dreact", prefix="!/"))
async def cmd_dreact(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    
    if not message.reply_to_message:
        return await safe_reply(message, font("⚠️ Please reply to the user!"))
        
    uid = message.reply_to_message.from_user.id
    if uid in react_targets:
        del react_targets[uid]
        save_db()
    
    await safe_reply(message, font("🛑 Auto-react stopped for this user."))

@dp.message(Command("addsudo", prefix="!"))
async def cmd_addsudo(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_owner(message.from_user.id): return await safe_reply(message, font("❌ Only OWNER can do this."))
    uid, name = await get_target_info(message, command.args)
    if uid:
        SUDO_USERS.add(uid)
        save_sudo()
        await safe_reply(message, font(f"👑 `{name}` (`{uid}`) added as SUDO ✅"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("delsudo", prefix="!"))
async def cmd_delsudo(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_owner(message.from_user.id): return await safe_reply(message, font("❌ Only OWNER can do this."))
    uid, name = await get_target_info(message, command.args)
    if uid and uid in SUDO_USERS:
        SUDO_USERS.remove(uid)
        save_sudo()
        await safe_reply(message, font(f"🗑 `{name}` (`{uid}`) removed from SUDO ❌"), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("listsudo", prefix="!"))
async def cmd_listsudo(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    
    sudo_list = []
    for u in SUDO_USERS:
        name = user_names.get(u, "Admin")
        sudo_list.append(f"• [{name}](tg://user?id={u}) (`{u}`)")
        
    await safe_reply(message, font("👑 SUDO Users:\n\n") + "\n".join(sudo_list), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("mute", prefix="!"))
async def cmd_mute(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, name = await get_target_info(message, command.args)
    if uid:
        muted_users.add(uid)
        save_db()
        await safe_reply(message, font(f"🔇 User [{name}](tg://user?id={uid}) muted."), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("unmute", prefix="!"))
async def cmd_unmute(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, name = await get_target_info(message, command.args)
    if uid and uid in muted_users:
        muted_users.remove(uid)
        save_db()
        await safe_reply(message, font(f"🔊 User [{name}](tg://user?id={uid}) unmuted."), parse_mode=ParseMode.MARKDOWN)

@dp.message(Command("mutelist", prefix="!"))
async def cmd_mutelist(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not muted_users: return await safe_reply(message, font("📭 No muted users."))
    
    mute_list = []
    for u in muted_users:
        name = user_names.get(u, "Muted User")
        mute_list.append(f"• [{name}](tg://user?id={u}) (`{u}`)")
        
    await safe_reply(message, font("🔇 Muted Users:\n\n") + "\n".join(mute_list), parse_mode=ParseMode.MARKDOWN)

async def set_admin(bot, chat_id, uid, promote_all=True):
    return await bot.promote_chat_member(
        chat_id=chat_id, user_id=uid, is_anonymous=False,
        can_change_info=promote_all, can_delete_messages=promote_all,
        can_invite_users=promote_all, can_restrict_members=promote_all,
        can_pin_messages=promote_all, can_promote_members=promote_all,
        can_manage_chat=promote_all, can_manage_video_chats=promote_all
    )

@dp.message(Command("promote", prefix="!"))
async def cmd_promote(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return
    try:
        await set_admin(bot, message.chat.id, uid, True)
        await safe_reply(message, font("✅ Promoted successfully."))
    except Exception as e:
        await safe_reply(message, font(f"❌ Error: {e}"))

@dp.message(Command("demote", prefix="!"))
async def cmd_demote(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return
    try:
        await set_admin(bot, message.chat.id, uid, False)
        await safe_reply(message, font("🛑 Demoted."))
    except Exception: pass

@dp.message(Command("promoteallbots", prefix="!"))
async def cmd_promoteallbots(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    s = 0
    for b in bots:
        try:
            await set_admin(b, message.chat.id, b.id, True)
            s += 1
        except Exception: pass
    await safe_reply(message, font(f"🤖 Promoted {s} bots."))

@dp.message(Command("promoteall", prefix="!"))
async def cmd_promoteall(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    s = 0
    for uid in list(known_users):
        try:
            await set_admin(bot, message.chat.id, uid, True)
            s += 1
        except Exception: pass
    await safe_reply(message, font(f"✅ Promoted {s} users."))

@dp.message(Command("getlink", prefix="!"))
async def cmd_getlink(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    try:
        cid = int(command.args.strip())
        invite = await bot.export_chat_invite_link(cid)
        await safe_reply(message, font(f"🩷🫧 Invite link:\n{invite}"), parse_mode=ParseMode.MARKDOWN)
    except Exception: pass

@dp.message(Command("getallactivelinks", prefix="!"))
async def cmd_getallactivelinks(message: types.Message, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if not known_chats: return await safe_reply(message, font("⚠️ No known chats yet."))
    links = []
    for cid in list(known_chats):
        if cid > 0: continue
        try:
            invite = await bot.export_chat_invite_link(cid)
            links.append(f"• **{cid}**: {invite}")
        except Exception: pass
    txt = "\n".join(links) if links else font("❌ Could not generate any links.")
    await safe_reply(message, font("🔗 **Active Group Links:**\n\n") + txt, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)

@dp.message(Command("broadcast", prefix="!"))
async def cmd_broadcast(message: types.Message, command: CommandObject, bot: Bot):
    leader = await get_group_leader(message.chat.id)
    if not leader or bot.id != leader.id: return
    if not is_sudo(message.from_user.id): return
    if message.reply_to_message:
        target = message.reply_to_message
        is_copy = True
    else:
        if not command.args:
            return await safe_reply(message, font("⚠️ Usage: !broadcast <text> or reply to photo/sticker/media"), parse_mode=ParseMode.MARKDOWN)
        target_text = command.args.strip()
        is_copy = False

    count = 0
    groups = [cid for cid in known_chats if cid < 0]
    for cid in groups:
        try:
            if is_copy:
                await bot.copy_message(chat_id=cid, from_chat_id=target.chat.id, message_id=target.message_id)
            else:
                await bot.send_message(cid, target_text)
            count += 1
        except:
            pass
    await safe_reply(message, font(f"📣 **BROADCAST COMPLETE**\n✅ Sent to {count}/{len(groups)} groups!"), parse_mode=ParseMode.MARKDOWN)

@dp.callback_query(F.data.startswith("tk_"))
async def callback_query_handler(query: types.CallbackQuery, bot: Bot):
    if query.from_user.id not in SUDO_USERS:
        return await query.answer(font("❌ You are not SUDO/Owner."), show_alert=True)
    
    data = query.data.split("_")
    task_id = data[1]
    action = data[2]
    menu = active_menus.get(task_id)
    if not menu:
        return await query.answer(font("❌ Menu expired or task already running."), show_alert=True)
    
    try:
        if action == "tgl":
            idx = int(data[3])
            if idx in menu['selected']: menu['selected'].remove(idx)
            else: menu['selected'].add(idx)
            await bot.edit_message_reply_markup(chat_id=query.message.chat.id, message_id=query.message.message_id, reply_markup=get_selector_keyboard(task_id))
            await query.answer()
        elif action == "all":
            menu['selected'] = set(range(len(bots)))
            await bot.edit_message_reply_markup(chat_id=query.message.chat.id, message_id=query.message.message_id, reply_markup=get_selector_keyboard(task_id))
            await query.answer()
        elif action == "none":
            menu['selected'].clear()
            await bot.edit_message_reply_markup(chat_id=query.message.chat.id, message_id=query.message.message_id, reply_markup=get_selector_keyboard(task_id))
            await query.answer()
        elif action == "start":
            if not menu['selected']:
                return await query.answer(font("⚠️ Select at least one bot!"), show_alert=True)
            await query.answer(font("🚀 Firing tasks!"))
            await bot.edit_message_text(font(f"✅ Started **{menu['cmd'].upper()}** with {len(menu['selected'])} bots!"), chat_id=query.message.chat.id, message_id=query.message.message_id, parse_mode=ParseMode.MARKDOWN)
            for idx in menu['selected']:
                bt = bots[idx]
                run_id = str(uuid.uuid4())
                c_id = menu['chat_id']
                if menu['cmd'] == "pfp":
                    if c_id not in pfp_tasks: pfp_tasks[c_id] = []
                    pfp_tasks[c_id].append(run_id)
                    asyncio.create_task(pfp_loop_worker(bt, c_id, run_id))
                elif menu['cmd'] == "stickerspm":
                    if c_id not in sticker_spm_tasks: sticker_spm_tasks[c_id] = []
                    sticker_spm_tasks[c_id].append(run_id)
                    asyncio.create_task(media_spm_sender(bt, c_id, "sticker", menu['payload'], sticker_spm_tasks, run_id))
                elif menu['cmd'] == "gifspm":
                    if c_id not in gif_spm_tasks: gif_spm_tasks[c_id] = []
                    gif_spm_tasks[c_id].append(run_id)
                    asyncio.create_task(media_spm_sender(bt, c_id, "gif", menu['payload'], gif_spm_tasks, run_id))
                elif menu['cmd'] == "mediaspm":
                    if c_id not in media_spm_tasks: media_spm_tasks[c_id] = []
                    media_spm_tasks[c_id].append(run_id)
                    asyncio.create_task(media_spm_sender(bt, c_id, menu['type'], menu['payload'], media_spm_tasks, run_id))
                elif menu['cmd'] == "voicespm":
                    if c_id not in voice_spm_tasks: voice_spm_tasks[c_id] = []
                    voice_spm_tasks[c_id].append(run_id)
                    asyncio.create_task(media_spm_sender(bt, c_id, "voice", menu['payload'], voice_spm_tasks, run_id))
            del active_menus[task_id]
    except TelegramBadRequest as e:
        if "message is not modified" in str(e).lower():
            await query.answer()

@dp.message()
async def global_message_handler(message: types.Message, bot: Bot):
    chat_id = message.chat.id
    uid = message.from_user.id
    
    
    known_chats.add(chat_id)
    known_users.add(uid)
    user_names[uid] = message.from_user.first_name
    if message.from_user.username:
        username_to_id[message.from_user.username.lower()] = uid

    
    if uid in react_targets:
        try:
            emoji_to_react = react_targets[uid]
            await bot.set_message_reaction(
                chat_id=chat_id,
                message_id=message.message_id,
                reaction=[ReactionTypeEmoji(type='emoji', emoji=emoji_to_react)]
            )
        except Exception:
            pass


    leader = await get_group_leader(chat_id)
    if not leader or bot.id != leader.id: 
        return

    
    if uid in react_targets:
        try:
            emoji_to_react = react_targets[uid]
            await bot.set_message_reaction(
                chat_id=chat_id,
                message_id=message.message_id,
                reaction=[ReactionTypeEmoji(type='emoji', emoji=emoji_to_react)]
            )
        except Exception as e:
            pass

    if uid in reply_mafi_targets and REPLY_MAFI_TEXTS:
        try:
            await message.reply(random.choice(REPLY_MAFI_TEXTS))
        except Exception: pass

    if uid in targetslide_targets and TARGET_SLIDE_TEXTS:
        target_name = targetslide_targets[uid]
        mention = f"[{target_name}](tg://user?id={uid})"
        text = random.choice(TARGET_SLIDE_TEXTS).replace("{name}", mention)
        try:
            await message.reply(text, parse_mode=ParseMode.MARKDOWN)
        except Exception: pass

    if chat_id in swipe_mode:
        name_arg = swipe_mode[chat_id]
        template = random.choice(SWIPE_TEXTS)
        try:
            await message.reply(template.replace("NAME", name_arg), parse_mode=ParseMode.MARKDOWN)
        except Exception: pass

async def main():
    print(f"\n{GREEN}⏳ INITIALIZING...{RESET}\n")
    for token in TOKENS:
        if token.strip():
            bot_instance = Bot(token=token.strip())
            bots.append(bot_instance)
    for b in bots:
        try:
            me = await b.get_me()
            bot_usernames.append(me.username)
            print(f"{GREEN}✅ CONNECTED SUCCESSFULLY: @{me.username}{RESET}")
        except Exception as e:
            print(f"{RED}❌ Error starting a bot: {e}{RESET}")
    print(f"\n{GREEN}SWRAJ V3 STARTED!{RESET}\n")
    
    await dp.start_polling(*bots, drop_pending_updates=True)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        save_db()
        print(f"\n{RED}🛑 SHUTTING DOWN SWRAJ...{RESET}")
