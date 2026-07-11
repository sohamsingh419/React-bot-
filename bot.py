"""
Telegram Unlimited Reaction Bot - Python Version
Original JS Bot ka Python mein improved version

Features:
- Unlimited reactions on any Telegram post
- Channel join verification
- 5 min cooldown between orders
- Admin panel with stats
- Broadcast message feature
- Order history logging

Created by: Ishan (Python version by AI)
"""

import logging
import asyncio
import aiohttp
from datetime import datetime
from typing import Dict, Set, Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

from config import (
    BOT_TOKEN,
    ADMIN_ID,
    REQUIRED_CHANNELS,
    CHANNEL_LINKS,
    API_BASE_URL,
    API_TOKEN,
    ORDER_COOLDOWN,
    MESSAGES,
    REACTION_TYPES,
)

# ============== LOGGING SETUP ==============
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ============== STATE DEFINITIONS ==============
# Conversation states
CHOOSING_TYPE, AWAITING_URL, ADMIN_BROADCAST = range(3)

# ============== DATA STORAGE ==============
# In-memory storage (production mein database use karein)
order_cooldown: Dict[int, float] = {}  # user_id -> last_order_timestamp
total_orders: int = 0
total_users: Set[int] = set()
user_sessions: Dict[int, dict] = {}  # user_id -> session data


# ============== HELPER FUNCTIONS ==============

def get_cooldown_time(user_id: int) -> int:
    """Check remaining cooldown time in minutes"""
    last_time = order_cooldown.get(user_id, 0)
    now = datetime.now().timestamp()
    remaining = ORDER_COOLDOWN - (now - last_time)
    return max(0, int(remaining / 60))


def is_on_cooldown(user_id: int) -> bool:
    """Check if user is on cooldown"""
    return get_cooldown_time(user_id) > 0


def format_admin_panel() -> str:
    """Format admin panel message"""
    return (
        f"🔐 <b>Admin Panel</b>\n\n"
        f"👥 Total Users: {len(total_users)}\n"
        f"📊 Total Orders: {total_orders}\n"
        f"⏱ Order Cooldown: {ORDER_COOLDOWN // 60} minutes"
    )


# ============== CHANNEL VERIFICATION ==============

async def check_channel_membership(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> list:
    """Check which required channels the user hasn't joined"""
    not_joined = []
    for channel_id in REQUIRED_CHANNELS:
        try:
            member = await context.bot.get_chat_member(channel_id, user_id)
            if member.status in ["left", "kicked"]:
                not_joined.append(channel_id)
        except Exception as e:
            logger.warning(f"Could not check membership for channel {channel_id}: {e}")
            not_joined.append(channel_id)
    return not_joined


def get_join_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard with channel join buttons"""
    keyboard = []
    for i, link in enumerate(CHANNEL_LINKS, 1):
        keyboard.append([InlineKeyboardButton(f"📢 Join Channel {i}", url=link)])
    keyboard.append([InlineKeyboardButton("✅ I Joined", callback_data="verify_join")])
    return InlineKeyboardMarkup(keyboard)


# ============== COMMAND HANDLERS ==============

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command - Entry point"""
    user = update.effective_user
    user_id = user.id
    
    # Track user
    total_users.add(user_id)
    logger.info(f"New user started: {user.first_name} [{user_id}]")
    
    # Check channel membership
    not_joined = await check_channel_membership(user_id, context)
    
    if not_joined:
        await update.message.reply_text(
            MESSAGES["not_joined"],
            reply_markup=get_join_keyboard(),
        )
        return
    
    # Show welcome message with order button
    keyboard = [[InlineKeyboardButton("🚀 Order Reaction Now", callback_data="order_reaction")]]
    await update.message.reply_text(
        MESSAGES["welcome"],
        reply_markup=InlineKeyboardMarkup(keyboard),
    )
    
    # Notify admin about new user (except admin themselves)
    if user_id != ADMIN_ID:
        try:
            await context.bot.send_message(
                ADMIN_ID,
                f"🆕 <b>New User Started</b>\n"
                f"Name: {user.first_name}\n"
                f"ID: <code>{user_id}</code>\n"
                f"Username: @{user.username or 'N/A'}",
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error(f"Failed to notify admin: {e}")


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /admin command - Admin panel"""
    user_id = update.effective_user.id
    
    if user_id != ADMIN_ID:
        await update.message.reply_text(MESSAGES["admin_unauthorized"])
        return
    
    keyboard = [[InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")]]
    await update.message.reply_text(
        format_admin_panel(),
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command - Show bot statistics"""
    user_id = update.effective_user.id
    
    if user_id != ADMIN_ID:
        return
    
    uptime = "Bot is running!"
    stats_text = (
        f"📊 <b>Bot Statistics</b>\n\n"
        f"👥 Total Users: {len(total_users)}\n"
        f"📦 Total Orders: {total_orders}\n"
        f"⏱ Cooldown: {ORDER_COOLDOWN // 60} min\n"
        f"🔧 Status: {uptime}"
    )
    await update.message.reply_text(stats_text, parse_mode="HTML")


# ============== CALLBACK QUERY HANDLERS ==============

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all callback queries"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    data = query.data
    
    # Verify join button
    if data == "verify_join":
        not_joined = await check_channel_membership(user_id, context)
        if not_joined:
            await query.edit_message_text(
                MESSAGES["not_joined"],
                reply_markup=get_join_keyboard(),
            )
        else:
            keyboard = [[InlineKeyboardButton("🚀 Order Reaction Now", callback_data="order_reaction")]]
            await query.edit_message_text(
                MESSAGES["welcome"],
                reply_markup=InlineKeyboardMarkup(keyboard),
            )
        return
    
    # Order reaction button
    if data == "order_reaction":
        # Check cooldown
        if is_on_cooldown(user_id):
            wait_time = get_cooldown_time(user_id)
            await query.edit_message_text(
                MESSAGES["cooldown"].format(wait_time=wait_time),
            )
            return
        
        # Start conversation
        user_sessions[user_id] = {"step": "awaiting_type"}
        await query.edit_message_text(MESSAGES["enter_type"])
        return CHOOSING_TYPE
    
    # Admin broadcast button
    if data == "admin_broadcast" and user_id == ADMIN_ID:
        user_sessions[user_id] = {"step": "awaiting_broadcast"}
        await query.edit_message_text("📢 Send the message you want to broadcast to all users.")
        return ADMIN_BROADCAST
    
    # Order again button
    if data == "order_again":
        if is_on_cooldown(user_id):
            wait_time = get_cooldown_time(user_id)
            await query.edit_message_text(
                MESSAGES["cooldown"].format(wait_time=wait_time),
            )
            return
        
        user_sessions[user_id] = {"step": "awaiting_type"}
        await query.edit_message_text(MESSAGES["enter_type"])
        return CHOOSING_TYPE


# ============== CONVERSATION HANDLERS ==============

async def handle_reaction_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle reaction type selection (1 or 2)"""
    user_id = update.effective_user.id
    text = update.message.text.strip()
    
    if text not in ["1", "2"]:
        await update.message.reply_text(MESSAGES["invalid_type"])
        return CHOOSING_TYPE
    
    # Store reaction type and ask for URL
    user_sessions[user_id]["type"] = text
    user_sessions[user_id]["step"] = "awaiting_url"
    
    await update.message.reply_text(MESSAGES["enter_url"])
    return AWAITING_URL


async def handle_post_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle Telegram post URL and place reaction order"""
    user_id = update.effective_user.id
    user = update.effective_user
    url = update.message.text.strip()
    session = user_sessions.get(user_id, {})
    reaction_type = session.get("type", "1")
    
    # Send processing message
    processing_msg = await update.message.reply_text("🔄 Processing your order... Please wait.")
    
    # Call API
    api_url = f"{API_BASE_URL}?token={API_TOKEN}&url={url}&type={reaction_type}"
    
    try:
        async with aiohttp.ClientSession() as session_http:
            async with session_http.get(api_url, timeout=aiohttp.ClientTimeout(total=30)) as response:
                result = await response.json()
                
                if result.get("status") == "success":
                    # Update stats
                    global total_orders
                    total_orders += 1
                    order_cooldown[user_id] = datetime.now().timestamp()
                    
                    # Delete processing message
                    await processing_msg.delete()
                    
                    # Send success message
                    keyboard = [[InlineKeyboardButton("🔄 Order Again", callback_data="order_again")]]
                    await update.message.reply_text(
                        f"{MESSAGES['success']}\n\n"
                        f"📌 Type: {REACTION_TYPES.get(reaction_type, 'Unknown')}\n"
                        f"🔗 URL: {url[:50]}...",
                        reply_markup=InlineKeyboardMarkup(keyboard),
                    )
                    
                    # Notify admin
                    if user_id != ADMIN_ID:
                        try:
                            await context.bot.send_message(
                                ADMIN_ID,
                                f"🆕 <b>New Order Placed</b>\n"
                                f"User: {user.first_name} [{user_id}]\n"
                                f"Type: {REACTION_TYPES.get(reaction_type)}\n"
                                f"URL: {url}",
                                parse_mode="HTML",
                            )
                        except Exception as e:
                            logger.error(f"Failed to notify admin: {e}")
                
                else:
                    await processing_msg.delete()
                    error_msg = result.get("message", "Unknown error")
                    await update.message.reply_text(
                        MESSAGES["failed"].format(error=error_msg),
                    )
    
    except asyncio.TimeoutError:
        await processing_msg.delete()
        await update.message.reply_text("⏱ Request timed out. Please try again.")
    
    except Exception as e:
        logger.error(f"API error: {e}")
        await processing_msg.delete()
        await update.message.reply_text(MESSAGES["api_error"])
    
    # Clear session
    user_sessions.pop(user_id, None)
    return ConversationHandler.END


async def handle_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle admin broadcast message"""
    user_id = update.effective_user.id
    message = update.message
    
    if user_id != ADMIN_ID:
        return ConversationHandler.END
    
    # Broadcast to all users
    sent_count = 0
    failed_count = 0
    
    status_msg = await update.message.reply_text("📢 Broadcasting... Please wait.")
    
    for uid in total_users:
        if uid == ADMIN_ID:
            continue
        try:
            # Forward or copy the original message
            if message.text:
                await context.bot.send_message(uid, message.text)
            elif message.photo:
                await context.bot.send_photo(uid, message.photo[-1].file_id, caption=message.caption)
            elif message.video:
                await context.bot.send_video(uid, message.video.file_id, caption=message.caption)
            elif message.document:
                await context.bot.send_document(uid, message.document.file_id, caption=message.caption)
            else:
                await message.copy(uid)
            sent_count += 1
            await asyncio.sleep(0.05)  # Rate limit protection
        except Exception as e:
            failed_count += 1
            logger.warning(f"Failed to send to {uid}: {e}")
    
    await status_msg.delete()
    await update.message.reply_text(
        MESSAGES["broadcast_sent"].format(count=sent_count) + f"\n❌ Failed: {failed_count}"
    )
    
    # Clear session
    user_sessions.pop(user_id, None)
    return ConversationHandler.END


# ============== CANCEL HANDLER ==============

async def cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel current conversation"""
    user_id = update.effective_user.id
    user_sessions.pop(user_id, None)
    await update.message.reply_text("❌ Operation cancelled. Use /start to begin again.")
    return ConversationHandler.END


# ============== ERROR HANDLER ==============

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error: {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "⚠️ An error occurred. Please try again or use /start."
        )


# ============== MAIN FUNCTION ==============

def main():
    """Start the bot"""
    print("🤖 Starting Telegram Reaction Bot...")
    print("=" * 50)
    
    # Check if token is set
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ ERROR: Please set your BOT_TOKEN in config.py first!")
        print("   Get your token from @BotFather on Telegram.")
        return
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add conversation handler for reaction ordering
    reaction_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(handle_callback, pattern="^order_reaction$"),
        ],
        states={
            CHOOSING_TYPE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_reaction_type),
            ],
            AWAITING_URL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_post_url),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_conversation)],
    )
    
    # Add conversation handler for admin broadcast
    broadcast_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(handle_callback, pattern="^admin_broadcast$"),
        ],
        states={
            ADMIN_BROADCAST: [
                MessageHandler(filters.ALL & ~filters.COMMAND, handle_broadcast),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_conversation)],
    )
    
    # Add handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(reaction_conv)
    application.add_handler(broadcast_conv)
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_error_handler(error_handler)
    
    print("✅ Bot is running!")
    print("   Use Ctrl+C to stop")
    print("=" * 50)
    
    # Run the bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
