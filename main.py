import asyncio
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler
from config import BOT_TOKEN, logger
from commands import (
    aadhar_command,
    aadharfamily_command,
    admin_ban,
    admin_broadcast,
    admin_delete_user,
    admin_help,
    admin_history,
    admin_protect,
    admin_protected_list,
    admin_search_user,
    admin_stats,
    admin_unban,
    admin_unprotect,
    admin_users,
    email_command,
    ff_command,
    gst_command,
    help_command,
    insta_command,
    ip_command,
    leak_command,
    music_command,
    num_command,
    pakinfo_command,
    pincode_command,
    start,
    tgnum_command,
    vehicle_command,
    verify_callback,
)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass


def start_health_server() -> None:
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def main() -> None:
    start_health_server()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = Application.builder().token(BOT_TOKEN).build()

    # User commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("num", num_command))
    app.add_handler(CommandHandler("aadhar", aadhar_command))
    app.add_handler(CommandHandler("pincode", pincode_command))
    app.add_handler(CommandHandler("tgnum", tgnum_command))
    app.add_handler(CommandHandler("gst", gst_command))
    app.add_handler(CommandHandler("aadharfamily", aadharfamily_command))
    app.add_handler(CommandHandler("email", email_command))
    app.add_handler(CommandHandler("ip", ip_command))
    app.add_handler(CommandHandler("insta", insta_command))
    app.add_handler(CommandHandler("ff", ff_command))
    app.add_handler(CommandHandler("vehicle", vehicle_command))
    app.add_handler(CommandHandler("leak", leak_command))
    app.add_handler(CommandHandler("pakinfo", pakinfo_command))
    app.add_handler(CommandHandler("music", music_command))
    app.add_handler(CommandHandler("help", help_command))

    # Admin commands
    app.add_handler(CommandHandler("users", admin_users))
    app.add_handler(CommandHandler("stats", admin_stats))
    app.add_handler(CommandHandler("bcast", admin_broadcast))
    app.add_handler(CommandHandler("protect", admin_protect))
    app.add_handler(CommandHandler("unprotect", admin_unprotect))
    app.add_handler(CommandHandler("protectedlist", admin_protected_list))
    app.add_handler(CommandHandler("ban", admin_ban))
    app.add_handler(CommandHandler("unban", admin_unban))
    app.add_handler(CommandHandler("deleteuser", admin_delete_user))
    app.add_handler(CommandHandler("searchuser", admin_search_user))
    app.add_handler(CommandHandler("history", admin_history))
    app.add_handler(CommandHandler("adminhelp", admin_help))

    # Callback
    app.add_handler(CallbackQueryHandler(verify_callback, pattern="^verify_join$"))

    logger.info("🤖 Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
