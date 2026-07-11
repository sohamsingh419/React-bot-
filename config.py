"""
Configuration file for Telegram Reaction Bot
Change these settings as per your need
"""

# ============== BOT SETTINGS ==============
# Apna Bot Token yahan daalein (BotFather se lein)
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

# Admin ka Telegram User ID (Admin panel access ke liye)
ADMIN_ID = 7126663855  # Apna admin ID yahan daalein

# ============== CHANNEL SETTINGS ==============
# Jin channels ko join karna zaroori hai (use krwane se pehle)
# Format: -100XXXXXXXXXX (channel ID with -100 prefix)
REQUIRED_CHANNELS = [
    -1002317376591,  # Channel 1 ID
    -1002327711543,  # Channel 2 ID
]

# Channel ke invite links (buttons ke liye)
CHANNEL_LINKS = [
    "https://t.me/channel1",  # Channel 1 link
    "https://t.me/channel2",  # Channel 2 link
]

# ============== API SETTINGS ==============
# Reaction API ka URL - Ye wahi API hai jo reactions provide karta hai
API_BASE_URL = "https://xwalletbot.shop/ISHANX/tg-reaction.php"
API_TOKEN = "ishanx-vip"  # API authentication token

# ============== COOLDOWN SETTINGS ==============
# Har order ke baad kitna wait karna hai (seconds mein)
# Default: 300 = 5 minutes
ORDER_COOLDOWN = 300

# ============== MESSAGES ==============
# Custom messages jo user ko dikhaye jayenge
MESSAGES = {
    "welcome": "👋 Welcome to Unlimited Reaction Bot!\n\nChoose an option:",
    "not_joined": "❌ Please join both required channels to continue.",
    "cooldown": "⏳ Please wait {wait_time} more minute(s) before placing another order.",
    "enter_type": "📌 Send reaction type:\n\n1️⃣ = Positive Reaction\n2️⃣ = Negative Reaction",
    "invalid_type": "❌ Invalid input. Please send '1' or '2'.",
    "enter_url": "🔗 Please send the Telegram post URL.",
    "success": "✅ Reaction placed successfully!",
    "failed": "❌ Failed: {error}",
    "api_error": "⚠️ API request failed. Please try again later.",
    "order_again": "🔄 Want to order again?",
    "broadcast_sent": "📢 Broadcast sent to {count} users.",
    "admin_unauthorized": "🚫 You are not authorized to use this command.",
    "contact_admin": "📞 Please contact @Ishan_ofc for help.",
}

# Reaction type mapping
REACTION_TYPES = {
    "1": "Positive",
    "2": "Negative",
}
