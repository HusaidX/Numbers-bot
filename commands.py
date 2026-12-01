import json
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from config import (
    ADMIN_ID,
    CHANNEL_1_ID,
    CHANNEL_1_NAME,
    CHANNEL_2_ID,
    CHANNEL_2_NAME,
    call_service,
    check_force_join,
    clean,
    escape_md,
    format_entry,
    is_admin,
    is_member,
    join_keyboard,
    load_banned,
    load_history,
    load_protected,
    load_users,
    log_search,
    logger,
    register_user,
    result_keyboard,
    save_banned,
    save_protected,
    save_users,
    split_message,
)


# ===================== CALLBACK =====================

async def verify_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    bot = context.bot

    joined1 = await is_member(bot, user_id, CHANNEL_1_ID)
    joined2 = await is_member(bot, user_id, CHANNEL_2_ID)

    if joined1 and joined2:
        await query.edit_message_text(
            "✅ *Verified\\! You can now use the bot\\.*\n\n"
            "📲 Type `/num <mobile_number>` to get started\\.",
            parse_mode="MarkdownV2",
        )
    else:
        not_joined = []
        if not joined1:
            not_joined.append(CHANNEL_1_NAME)
        if not joined2:
            not_joined.append(CHANNEL_2_NAME)

        await query.edit_message_text(
            "❌ *Still not joined\\!*\n\n"
            f"⚠️ *Pending channels:* {', '.join(not_joined)}\n\n"
            "Please join both channels and verify again ✅",
            parse_mode="MarkdownV2",
            reply_markup=join_keyboard(),
        )


# ===================== USER COMMANDS =====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    is_new = register_user(user)

    if is_new:
        users = load_users()
        total = len(users)
        username_display = f"@{user.username}" if user.username else "No Username"
        notify_msg = (
            f"🆕 *New User Joined!*\n\n"
            f"👤 *Name:* {user.first_name}\n"
            f"🔗 *Username:* {username_display}\n"
            f"🆔 *User ID:* `{user.id}`\n"
            f"📊 *Total Users Now:* `{total}`\n"
            f"🕒 *Time:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        try:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=notify_msg,
                parse_mode="Markdown"
            )
        except Exception as e:
            logger.warning(f"Admin notify failed: {e}")

    await update.message.reply_text(
        "🔍 *Welcome to Number Info Bot!*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📲 *Available Commands:*\n\n"
        "`/num` - Mobile Number Info\n"
        "`/aadhar` - Aadhar Card Info\n"
        "`/pincode` - Pincode Details\n"
        "`/tgnum` - Telegram ID to Mobile\n"
        "`/gst` - GST Number Info\n"
        "`/aadharfamily` - Aadhar to Family\n"
        "`/email` - Email Masked Leak Info\n"
        "`/ip` - IP Address Details\n"
        "`/insta` - Instagram Profile Info\n"
        "`/ff` - Free Fire ID Info\n"
        "`/vehicle` - Vehicle Info\n"
        "`/leak` - Data Leak Check\n"
        "`/pakinfo` - Pakistan Number Info\n"
        "`/music` - Music Search\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Type /help to see all commands.\n\n"
        "⚡ *Powered by @torven0day*",
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user_id = update.effective_user.id

    if is_admin(user_id):
        await update.message.reply_text(
            "🛠️ *Admin Help Panel*\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "👤 *User Commands*\n"
            "`/start` — Start the bot\n"
            "`/num` — Mobile number search\n"
            "`/aadhar` — Aadhar card info\n"
            "`/pincode` — Pincode details\n"
            "`/tgnum` — TG ID to mobile\n"
            "`/gst` — GST info\n"
            "`/aadharfamily` — Aadhar to family\n"
            "`/email` — Email masked leak info\n"
            "`/ip` — IP address lookup\n"
            "`/insta` — Instagram profile info\n"
            "`/ff` — Free Fire player info\n"
            "`/vehicle` — Vehicle registration info\n"
            "`/leak` — Data leak check\n"
            "`/pakinfo` — Pakistan number info\n"
            "`/music` — Music search\n"
            "`/help` — Show this help\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "📊 *Overview*\n"
            "`/stats` — Full bot stats + user list\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "👥 *User Management*\n"
            "`/users` — List all registered users\n"
            "`/searchuser` — Search by name/username\n"
            "`/deleteuser` — Remove user from DB\n"
            "`/history` — View user's search history\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "🚫 *Ban Management*\n"
            "`/ban` — Ban a user\n"
            "`/unban` — Unban a user\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "🔒 *Number Protection*\n"
            "`/protect` — Protect a number\n"
            "`/unprotect` — Remove protection\n"
            "`/protectedlist` — List all protected numbers\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "📢 *Broadcast*\n"
            "`/bcast` — Broadcast to all users\n",
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(
            "📖 *Help — Available Commands*\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "🤖 *Bot Commands:*\n\n"
            "🔹 `/start` — Start / Restart the bot\n"
            "🔹 `/num <number>` — Mobile number info\n"
            "🔹 `/aadhar <number>` — Aadhar card info\n"
            "🔹 `/pincode <code>` — Pincode details\n"
            "🔹 `/tgnum <tg_id>` — Telegram ID to mobile\n"
            "🔹 `/gst <gst_number>` — GST details\n"
            "🔹 `/aadharfamily <number>` — Aadhar to family members\n"
            "🔹 `/email <email>` — Email masked leak info\n"
            "🔹 `/ip <ip_address>` — IP address details\n"
            "🔹 `/insta <username>` — Instagram profile info\n"
            "🔹 `/ff <ff_id>` — Free Fire player info\n"
            "🔹 `/vehicle <number>` — Vehicle registration info\n"
            "🔹 `/leak <email>` — Check for masked leak info\n"
            "🔹 `/pakinfo <pak_num>` — Pakistan number info\n"
            "🔹 `/music <song_name>` — Music search\n"
            "🔹 `/help` — Show this help message\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "⚡ *Powered by @torven0day*",
            parse_mode="Markdown",
        )


async def num_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a number!\n\n"
            "Usage: `/num 78110171265`",
            parse_mode="Markdown",
        )
        return

    mobile_number = context.args[0].strip()

    if not mobile_number.isdigit():
        await update.message.reply_text("❌ Invalid input! Please enter digits only.")
        return

    if len(mobile_number) < 7 or len(mobile_number) > 15:
        await update.message.reply_text("❌ Invalid number length! Please enter a valid mobile number.")
        return

    protected = load_protected()
    if mobile_number in protected:
        await update.message.reply_text(
            "🔒 *This number is protected.*\n"
            "Its data is not available for search.",
            parse_mode="Markdown",
        )
        return

    log_search(user.id, mobile_number, "num")
    searching_msg = await update.message.reply_text(
        f"🔍 Searching `{mobile_number}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("num", mobile_number)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No data found for:* `{mobile_number}`\n\n"
            "This number may not be in our database.",
            parse_mode="Markdown"
        )
        return

    entries = [val for key, val in data.items() if key != "credit" and isinstance(val, dict)]
    if not entries:
        await update.message.reply_text(
            f"❌ *No data found for:* `{mobile_number}`\n\n"
            "This number may not be in our database.",
            parse_mode="Markdown"
        )
        return

    all_blocks = [f"🔎 *Number:* `{mobile_number}`\n📊 *Total Results: {len(entries)}*\n"]
    for i, entry in enumerate(entries, start=1):
        all_blocks.append(format_entry(i, entry))
    all_blocks.append("\n⚡ *Powered by @torven0day*")

    full_message = "\n".join(all_blocks)
    if len(full_message) <= 4096:
        await update.message.reply_text(full_message, parse_mode="Markdown", reply_markup=result_keyboard())
    else:
        chunks = split_message(full_message, 4096)
        for idx, chunk in enumerate(chunks):
            kb = result_keyboard() if idx == len(chunks) - 1 else None
            await update.message.reply_text(chunk, parse_mode="Markdown", reply_markup=kb)


async def aadhar_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide an Aadhar number!\n\n"
            "Usage: `/aadhar [Aadhaar Redacted]`",
            parse_mode="Markdown",
        )
        return

    aadhar_number = context.args[0].strip()
    log_search(user.id, "[Aadhaar Redacted]", "aadhar")
    searching_msg = await update.message.reply_text(
        "🔍 Searching Aadhar `[Aadhaar Redacted]` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("aadhar", aadhar_number)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            "❌ *No data found for Aadhar:* `[Aadhaar Redacted]`\n\n"
            "This Aadhar number may not be in our database.",
            parse_mode="Markdown"
        )
        return

    result = data.get("data", {}).get("result", {})
    output = (
        f"🪪 *Aadhar Card Information*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Aadhar:* `[Aadhaar Redacted]`\n"
        f"👤 *Name:* `{result.get('name', 'N/A')}`\n"
        f"👨 *Father:* `{result.get('father_name', 'N/A')}`\n"
        f"📅 *DOB:* `{result.get('dob', 'N/A')}`\n"
        f"⚥ *Gender:* `{result.get('gender', 'N/A')}`\n"
        f"🏠 *Address:* `{result.get('address', 'N/A')}`\n"
        f"📱 *Mobile:* `{result.get('mobile', 'N/A')}`\n"
        f"📧 *Email:* `{result.get('email', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def pincode_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a pincode!\n\n"
            "Usage: `/pincode 110001`",
            parse_mode="Markdown",
        )
        return

    pincode = context.args[0].strip()
    log_search(user.id, pincode, "pincode")
    searching_msg = await update.message.reply_text(
        f"🔍 Searching pincode `{pincode}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("pincode", pincode)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error") or not isinstance(data, list) or len(data) == 0:
        await update.message.reply_text(
            f"❌ *No data found for pincode:* `{pincode}`",
            parse_mode="Markdown"
        )
        return

    result = data[0] if data else {}
    output = (
        f"📍 *Pincode Information*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Pincode:* `{pincode}`\n"
        f"🏘️ *Area:* `{result.get('Name', 'N/A')}`\n"
        f"🏙️ *City:* `{result.get('District', 'N/A')}`\n"
        f"🗺️ *District:* `{result.get('District', 'N/A')}`\n"
        f"🏛️ *State:* `{result.get('State', 'N/A')}`\n"
        f"🌍 *Country:* `India`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def tgnum_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a Telegram ID / username!\n\n"
            "Usage: `/tgnum v_p_e`",
            parse_mode="Markdown",
        )
        return

    tg_query = context.args[0].strip()
    log_search(user.id, tg_query, "tgnum")
    searching_msg = await update.message.reply_text(
        f"🔍 Resolving Telegram `{tg_query}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("tgnum", tg_query)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No data found for:* `{tg_query}`",
            parse_mode="Markdown"
        )
        return

    output = (
        f"📞 *Telegram to Mobile Lookup*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 *Query:* `{tg_query}`\n"
        f"📱 *Mobile Number:* `{data.get('mobile', 'N/A')}`\n"
        f"🌍 *Country:* `{data.get('country', 'N/A')}`\n"
        f"📞 *Country Code:* `{data.get('country_code', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def gst_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a GST number!\n\n"
            "Usage: `/gst 19BOKPS7056D1ZI`",
            parse_mode="Markdown",
        )
        return

    gst_no = context.args[0].strip().upper()
    log_search(user.id, gst_no, "gst")
    searching_msg = await update.message.reply_text(
        f"🔍 Searching GST `{gst_no}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("gst", gst_no)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No data found for GST:* `{gst_no}`",
            parse_mode="Markdown"
        )
        return

    result = data.get("data", {}).get("result", {})
    output = (
        f"🏢 *GST Information*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *GST Number:* `{gst_no}`\n"
        f"🏭 *Business Name:* `{result.get('business_name', 'N/A')}`\n"
        f"📛 *Trade Name:* `{result.get('trade_name', 'N/A')}`\n"
        f"📅 *Registration Date:* `{result.get('registration_date', 'N/A')}`\n"
        f"🗺️ *State:* `{result.get('state', 'N/A')}`\n"
        f"✅ *Status:* `{result.get('status', 'N/A')}`\n"
        f"📋 *GSTIN Type:* `{result.get('gstin_type', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def aadharfamily_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide an Aadhar number!\n\n"
            "Usage: `/aadharfamily [Aadhaar Redacted]`",
            parse_mode="Markdown",
        )
        return

    aadhar_no = context.args[0].strip()
    log_search(user.id, "[Aadhaar Redacted]", "aadharfamily")
    searching_msg = await update.message.reply_text(
        "🔍 Searching family linked to Aadhar `[Aadhaar Redacted]` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("aadharfamily", aadhar_no)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            "❌ *No family data found for Aadhar:* `[Aadhaar Redacted]`",
            parse_mode="Markdown"
        )
        return

    result = data.get("data", {}).get("result", {})
    members = result.get("members", [])
    members_list = "\n".join([f"   • `{m.get('name', 'N/A')}` ({m.get('relation', 'N/A')}) - {m.get('age', 'N/A')} yrs" for m in members])
    output = (
        f"👨‍👩‍👧‍👦 *Aadhar Family Details*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Aadhar Number:* `[Aadhaar Redacted]`\n"
        f"👑 *Head of Family:* `{result.get('head_name', 'N/A')}`\n"
        f"\n👥 *Family Members:*\n{members_list}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def email_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide an email address!\n\n"
            "Usage: `/email rit16282@gmail.com`",
            parse_mode="Markdown",
        )
        return

    email = context.args[0].strip()
    log_search(user.id, email, "email")
    searching_msg = await update.message.reply_text(
        f"🔍 Checking masked leak info for `{email}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("email", email)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No data found for email:* `{email}`",
            parse_mode="Markdown"
        )
        return

    preview = json.dumps(data, indent=2, ensure_ascii=False)[:1800]
    output = (
        f"📧 *Email Masked Leak Info*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Email:* `{email}`\n"
        f"```json\n{preview}\n```\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def ip_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide an IP address!\n\n"
            "Usage: `/ip 8.8.8.8`",
            parse_mode="Markdown",
        )
        return

    ip_addr = context.args[0].strip()
    log_search(user.id, ip_addr, "ip")
    searching_msg = await update.message.reply_text(
        f"🔍 Looking up IP `{ip_addr}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("ip", ip_addr)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error") or data.get("status") == "fail":
        await update.message.reply_text(
            f"❌ *No data found for IP:* `{ip_addr}`",
            parse_mode="Markdown"
        )
        return

    output = (
        f"🌐 *IP Address Information*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *IP Address:* `{data.get('query', ip_addr)}`\n"
        f"🌍 *Country:* `{data.get('country', 'N/A')}`\n"
        f"🏙️ *City:* `{data.get('city', 'N/A')}`\n"
        f"🗺️ *Region:* `{data.get('regionName', 'N/A')}`\n"
        f"📮 *Postal:* `{data.get('zip', 'N/A')}`\n"
        f"📡 *ISP:* `{data.get('isp', 'N/A')}`\n"
        f"🏢 *Organization:* `{data.get('org', 'N/A')}`\n"
        f"📍 *Location:* {data.get('lat', 'N/A')}, {data.get('lon', 'N/A')}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def insta_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide an Instagram username!\n\n"
            "Usage: `/insta Sumit_Sharma2`",
            parse_mode="Markdown",
        )
        return

    insta_user = context.args[0].strip()
    log_search(user.id, insta_user, "insta")
    searching_msg = await update.message.reply_text(
        f"🔍 Searching Instagram profile `{insta_user}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("insta", insta_user)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No data found for Instagram:* `{insta_user}`",
            parse_mode="Markdown"
        )
        return

    result = data.get("data", {}).get("result", data.get("result", data))
    output = (
        f"📸 *Instagram Profile Info*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Username:* `{insta_user}`\n"
        f"👤 *Full Name:* `{result.get('full_name', result.get('name', 'N/A'))}`\n"
        f"👥 *Followers:* `{result.get('followers', result.get('followers_count', 'N/A'))}`\n"
        f"📌 *Following:* `{result.get('following', result.get('following_count', 'N/A'))}`\n"
        f"📷 *Posts:* `{result.get('posts', result.get('media_count', 'N/A'))}`\n"
        f"🔒 *Private:* `{result.get('is_private', 'N/A')}`\n"
        f"✅ *Verified:* `{result.get('is_verified', 'N/A')}`\n"
        f"📝 *Bio:* `{result.get('bio', result.get('biography', 'N/A'))}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def ff_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a Free Fire ID!\n\n"
            "Usage: `/ff 854127389`",
            parse_mode="Markdown",
        )
        return

    ff_id = context.args[0].strip()
    log_search(user.id, ff_id, "ff")
    searching_msg = await update.message.reply_text(
        f"🔍 Searching Free Fire ID `{ff_id}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("ff", ff_id)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No data found for Free Fire ID:* `{ff_id}`",
            parse_mode="Markdown"
        )
        return

    result = data.get("data", {}).get("result", {})
    basic = result.get("basicInfo", {})
    clan = result.get("clanBasicInfo", {})
    social = result.get("socialInfo", {})
    output = (
        f"🎮 *Free Fire Player Info*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 *Player ID:* `{ff_id}`\n"
        f"👤 *Nickname:* `{basic.get('nickname', 'N/A')}`\n"
        f"📊 *Level:* `{basic.get('level', 'N/A')}`\n"
        f"🌍 *Region:* `{basic.get('region', 'N/A')}`\n"
        f"🏆 *Rank:* `{basic.get('rank', 'N/A')}`\n"
        f"⭐ *Ranking Points:* `{basic.get('rankingPoints', 'N/A')}`\n"
        f"❤️ *Liked:* `{basic.get('liked', 'N/A')}`\n"
        f"📅 *Created:* `{basic.get('createAt', 'N/A')}`\n"
        f"🕐 *Last Login:* `{basic.get('lastLoginAt', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 *Clan:* `{clan.get('clanName', 'N/A')}` (Lvl {clan.get('clanLevel', 'N/A')})\n"
        f"👥 *Members:* `{clan.get('memberNum', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 *Bio:* `{social.get('signature', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def vehicle_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a vehicle number!\n\n"
            "Usage: `/vehicle RJ18CF3690`",
            parse_mode="Markdown",
        )
        return

    vehicle_no = " ".join(context.args).strip().upper()
    log_search(user.id, vehicle_no, "vehicle")
    searching_msg = await update.message.reply_text(
        f"🔍 Searching vehicle `{vehicle_no}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("vehicle", vehicle_no)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error") or data.get("status") != "success":
        await update.message.reply_text(
            f"❌ *No data found for vehicle:* `{vehicle_no}`",
            parse_mode="Markdown"
        )
        return

    basic = data.get("basic_info", {})
    vehicle = data.get("vehicle_details", {})
    owner = data.get("ownership_details", {})
    validity = data.get("validity", {})
    insurance = data.get("insurance", {})
    output = (
        f"🚗 *Vehicle Registration Details*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Vehicle No:* `{vehicle_no}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 *Owner:* `{basic.get('owner_name', 'N/A')}`\n"
        f"👨 *Father:* `{basic.get('fathers_name', 'N/A')}`\n"
        f"🏢 *RTO:* `{owner.get('registered_rto', 'N/A')}`\n"
        f"📋 *Owner Serial:* `{owner.get('owner_serial_no', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🏭 *Maker:* `{vehicle.get('maker_model', 'N/A')}`\n"
        f"🚘 *Model:* `{basic.get('model_name', 'N/A')}`\n"
        f"⛽ *Fuel:* `{vehicle.get('fuel_type', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📅 *Registration:* `{validity.get('registration_date', 'N/A')}`\n"
        f"✅ *Fitness Upto:* `{validity.get('fitness_upto', 'N/A')}`\n"
        f"🛡️ *Insurance Upto:* `{validity.get('insurance_upto', 'N/A')}`\n"
        f"⏳ *Vehicle Age:* `{validity.get('vehicle_age', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🛡️ *Insurance:* `{insurance.get('company', 'N/A')}`\n"
        f"📅 *Expiry:* `{insurance.get('expiry_date', 'N/A')}`\n"
        f"✅ *Status:* `{insurance.get('status', 'N/A')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def leak_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide an email to check for masked leak info!\n\n"
            "Usage: `/leak rit16282@gmail.com`",
            parse_mode="Markdown",
        )
        return

    query = " ".join(context.args).strip()
    log_search(user.id, query, "leak")
    searching_msg = await update.message.reply_text(
        f"🔍 Checking masked leak info for `{query}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("leak", query)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No leak data found for:* `{query}`",
            parse_mode="Markdown"
        )
        return

    preview = json.dumps(data, indent=2, ensure_ascii=False)[:1800]
    output = (
        f"🔓 *Masked Leak Check Report*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Query:* `{query}`\n"
        f"```json\n{preview}\n```\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def pakinfo_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a number!\n\n"
            "Usage: `/pakinfo 3840393463961`",
            parse_mode="Markdown",
        )
        return

    pak_num = context.args[0].strip()
    log_search(user.id, pak_num, "pakinfo")
    searching_msg = await update.message.reply_text(
        f"🔍 Searching `{pak_num}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("pakinfo", pak_num)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No data found for:* `{pak_num}`",
            parse_mode="Markdown"
        )
        return

    preview = json.dumps(data, indent=2, ensure_ascii=False)[:1800]
    output = (
        f"📄 *Pakistan Info Lookup*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Query:* `{pak_num}`\n"
        f"```json\n{preview}\n```\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


async def music_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await check_force_join(update, context):
        return

    user = update.effective_user
    register_user(user)

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a song name!\n\n"
            "Usage: `/music Sari se`",
            parse_mode="Markdown",
        )
        return

    song_query = " ".join(context.args).strip()
    log_search(user.id, song_query, "music")
    searching_msg = await update.message.reply_text(
        f"🎶 Searching music `{song_query}` ...\n⏳ Please wait...", parse_mode="Markdown"
    )

    data = await call_service("music", song_query)

    try:
        await searching_msg.delete()
    except Exception:
        pass

    if not data or data.get("error"):
        await update.message.reply_text(
            f"❌ *No music found for:* `{song_query}`",
            parse_mode="Markdown"
        )
        return

    preview = json.dumps(data, indent=2, ensure_ascii=False)[:1800]
    output = (
        f"🎶 *Music Search Results*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 *Song:* `{song_query}`\n"
        f"```json\n{preview}\n```\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ *Powered by @torven0day*"
    )
    await update.message.reply_text(output, parse_mode="Markdown", reply_markup=result_keyboard())


# ===================== ADMIN COMMANDS =====================

async def admin_users(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    users = load_users()
    total = len(users)
    if total == 0:
        await update.message.reply_text("📭 No users registered yet.")
        return

    lines = [f"👥 *Registered Users — Total: {total}*\n"]
    for i, (uid, info) in enumerate(users.items(), start=1):
        uname = f"@{info['username']}" if info.get("username") and info["username"] != "N/A" else "No Username"
        fname = info.get('first_name', 'N/A')
        lines.append(f"{i}\\. {escape_md(uname)} \\| `{info['id']}` \\| {escape_md(fname)}")

    for chunk in split_message("\n".join(lines), 4096):
        await update.message.reply_text(chunk, parse_mode="MarkdownV2")


async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    users = load_users()
    protected = load_protected()
    banned = load_banned()
    history = load_history()

    total_searches = sum(len(v) for v in history.values())
    banned_ids = [str(b) for b in banned]

    stats_msg = (
        f"📊 *Bot Statistics*\n\n"
        f"👥 *Total Users:* `{len(users)}`\n"
        f"🔒 *Protected Numbers:* `{len(protected)}`\n"
        f"🚫 *Banned Users:* `{len(banned)}`\n"
        f"🔍 *Total Searches Logged:* `{total_searches}`\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 *Registered Users:*\n"
    )

    if users:
        for i, (uid, info) in enumerate(users.items(), start=1):
            uname = f"@{info['username']}" if info.get("username") and info["username"] != "N/A" else "No Username"
            ban_tag = " 🚫" if str(uid) in banned_ids else ""
            fname = info.get('first_name', 'N/A')
            joined = info.get('joined', 'N/A')
            stats_msg += (
                f"\n{i}. {uname}{ban_tag}\n"
                f"    🆔 `{info['id']}` | {fname}\n"
                f"    📅 Joined: {joined}"
            )
    else:
        stats_msg += "\nNo users yet."

    for chunk in split_message(stats_msg, 4096):
        await update.message.reply_text(chunk, parse_mode="Markdown")


async def admin_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a message!\nUsage: `/bcast Your message here`",
            parse_mode="Markdown",
        )
        return

    broadcast_text = " ".join(context.args)
    users = load_users()
    total = len(users)
    if total == 0:
        await update.message.reply_text("📭 No users to broadcast to.")
        return

    status_msg = await update.message.reply_text(f"📤 Broadcasting to {total} users...")
    success = 0
    failed = 0

    for uid in users:
        try:
            await context.bot.send_message(
                chat_id=int(uid),
                text=f"📢 *Announcement*\n\n{broadcast_text}\n\n⚡ *@torven0day*",
                parse_mode="Markdown",
            )
            success += 1
        except Exception as e:
            logger.warning(f"Broadcast failed for {uid}: {e}")
            failed += 1

    await status_msg.edit_text(
        f"✅ *Broadcast Complete!*\n\n"
        f"📨 *Sent:* {success}\n"
        f"❌ *Failed:* {failed}\n"
        f"📊 *Total:* {total}",
        parse_mode="Markdown",
    )


async def admin_protect(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a number!\nUsage: `/protect 9876543210`",
            parse_mode="Markdown",
        )
        return

    number = context.args[0].strip()
    if not number.isdigit():
        await update.message.reply_text("❌ Invalid! Digits only.")
        return

    protected = load_protected()
    if number in protected:
        await update.message.reply_text(f"ℹ️ Number `{number}` is already protected.", parse_mode="Markdown")
        return

    protected.append(number)
    save_protected(protected)
    await update.message.reply_text(
        f"🔒 *Number Protected!*\n\n"
        f"📱 `{number}` will no longer appear in search results.\n"
        f"📊 Total protected: `{len(protected)}`",
        parse_mode="Markdown",
    )


async def admin_unprotect(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a number!\nUsage: `/unprotect 9876543210`",
            parse_mode="Markdown",
        )
        return

    number = context.args[0].strip()
    if not number.isdigit():
        await update.message.reply_text("❌ Invalid! Digits only.")
        return

    protected = load_protected()
    if number not in protected:
        await update.message.reply_text(f"ℹ️ Number `{number}` is not in the protected list.", parse_mode="Markdown")
        return

    protected.remove(number)
    save_protected(protected)
    await update.message.reply_text(
        f"🔓 *Number Unprotected!*\n\n"
        f"📱 `{number}` can now be searched again.\n"
        f"📊 Total protected: `{len(protected)}`",
        parse_mode="Markdown",
    )


async def admin_protected_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    protected = load_protected()
    if not protected:
        await update.message.reply_text("📭 No protected numbers.")
        return

    lines = [f"🔒 *Protected Numbers — Total: {len(protected)}*\n"] + [f"{i}. `{num}`" for i, num in enumerate(protected, start=1)]
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def admin_ban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a User ID!\nUsage: `/ban 123456789`",
            parse_mode="Markdown",
        )
        return

    uid = context.args[0].strip()
    if not uid.isdigit():
        await update.message.reply_text("❌ Invalid User ID.")
        return

    if int(uid) == ADMIN_ID:
        await update.message.reply_text("❌ You cannot ban yourself!")
        return

    banned = load_banned()
    if uid in [str(b) for b in banned]:
        await update.message.reply_text(f"ℹ️ User `{uid}` is already banned.", parse_mode="Markdown")
        return

    banned.append(uid)
    save_banned(banned)

    try:
        await context.bot.send_message(
            chat_id=int(uid),
            text="🚫 *You have been banned from using this bot.*",
            parse_mode="Markdown"
        )
    except Exception:
        pass

    await update.message.reply_text(
        f"🚫 *User Banned!*\n\n"
        f"🆔 User `{uid}` has been banned.\n"
        f"📊 Total banned: `{len(banned)}`",
        parse_mode="Markdown",
    )


async def admin_unban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a User ID!\nUsage: `/unban 123456789`",
            parse_mode="Markdown",
        )
        return

    uid = context.args[0].strip()
    banned = load_banned()
    if uid not in [str(b) for b in banned]:
        await update.message.reply_text(f"ℹ️ User `{uid}` is not banned.", parse_mode="Markdown")
        return

    banned = [b for b in banned if str(b) != uid]
    save_banned(banned)

    try:
        await context.bot.send_message(
            chat_id=int(uid),
            text="✅ *You have been unbanned! You can use the bot again.*",
            parse_mode="Markdown"
        )
    except Exception:
        pass

    await update.message.reply_text(
        f"✅ *User Unbanned!*\n\n"
        f"🆔 User `{uid}` can now use the bot again.",
        parse_mode="Markdown",
    )


async def admin_delete_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a User ID!\nUsage: `/deleteuser 123456789`",
            parse_mode="Markdown",
        )
        return

    uid = context.args[0].strip()
    users = load_users()
    if uid not in users:
        await update.message.reply_text(f"ℹ️ User `{uid}` not found in database.", parse_mode="Markdown")
        return

    deleted_info = users.pop(uid)
    save_users(users)
    uname = f"@{deleted_info.get('username')}" if deleted_info.get('username') and deleted_info['username'] != "N/A" else "No Username"
    await update.message.reply_text(
        f"🗑️ *User Deleted!*\n\n"
        f"👤 {uname} (`{uid}`) removed from database.\n"
        f"📊 Total users now: `{len(users)}`",
        parse_mode="Markdown",
    )


async def admin_search_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a search query!\nUsage: `/searchuser john`",
            parse_mode="Markdown",
        )
        return

    query = " ".join(context.args).lower().strip()
    users = load_users()
    results = []

    for uid, info in users.items():
        name = (info.get("first_name") or "").lower()
        uname = (info.get("username") or "").lower()
        if query in name or query in uname or query in uid:
            results.append((uid, info))

    if not results:
        await update.message.reply_text(f"🔍 No users found matching `{query}`.", parse_mode="Markdown")
        return

    lines = [f"🔍 *Search Results for* `{query}` *— {len(results)} found:*\n"]
    for i, (uid, info) in enumerate(results, start=1):
        uname = f"@{info['username']}" if info.get("username") and info["username"] != "N/A" else "No Username"
        lines.append(f"{i}. {uname} | `{info['id']}` | {info.get('first_name', 'N/A')}")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def admin_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a User ID!\nUsage: `/history 123456789`",
            parse_mode="Markdown",
        )
        return

    uid = context.args[0].strip()
    history = load_history()
    if uid not in history or not history[uid]:
        await update.message.reply_text(f"📭 No search history found for user `{uid}`.", parse_mode="Markdown")
        return

    records = history[uid]
    lines = [f"🕒 *Search History for* `{uid}` *— {len(records)} records:*\n"]
    for i, record in enumerate(reversed(records), start=1):
        lines.append(f"{i}. `{record['command']}` `{record['query']}` — {record['time']}")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def admin_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ This command is for admin only.")
        return

    await update.message.reply_text(
        "🛠️ *Admin Commands*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📊 *Overview*\n"
        "`/stats` — Full bot stats + user list\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "👥 *User Management*\n"
        "`/users` — List all registered users\n"
        "`/searchuser` — Search user by name/username\n"
        "`/deleteuser` — Remove user from database\n"
        "`/history` — View user's search history\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🚫 *Ban Management*\n"
        "`/ban` — Ban a user\n"
        "`/unban` — Unban a user\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🔒 *Number Protection*\n"
        "`/protect` — Protect a number\n"
        "`/unprotect` — Remove protection\n"
        "`/protectedlist` — List all protected numbers\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📢 *Broadcast*\n"
        "`/bcast` — Broadcast to all users\n",
        parse_mode="Markdown",
    )
