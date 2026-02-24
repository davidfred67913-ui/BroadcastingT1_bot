#!/usr/bin/env python3
"""
Telegram Broadcast Bot
A bot that collects messages and sends them to a specified username with delays.
Designed for Render Background Worker deployment.
"""

import os
import asyncio
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# States for conversation
MESSAGE, USERNAME, CONFIRM = range(3)

# Constants
MAX_MESSAGES = 50
DELAY_SECONDS = 10


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Start the conversation and ask for the message."""
    await update.message.reply_text(
        "👋 Welcome to the Broadcast Bot!\n\n"
        "Please send me the message you want to broadcast.\n"
        f"Note: Maximum {MAX_MESSAGES} messages can be sent in one batch."
    )
    return MESSAGE


async def collect_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Store the message and ask for the target username."""
    context.user_data["message"] = update.message.text
    
    await update.message.reply_text(
        "✅ Message received!\n\n"
        "Now, please enter the Telegram username of the recipient.\n"
        "Format: @username (without @) or just username"
    )
    return USERNAME


async def collect_username(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Store the username and ask for confirmation."""
    username = update.message.text.strip()
    
    # Remove @ if present
    if username.startswith("@"):
        username = username[1:]
    
    context.user_data["username"] = username
    message = context.user_data["message"]
    
    await update.message.reply_text(
        "📋 Please confirm the details:\n\n"
        f"📝 Message:\n{message}\n\n"
        f"👤 Target Username: @{username}\n\n"
        f"⚙️ Settings:\n"
        f"   • Max messages: {MAX_MESSAGES}\n"
        f"   • Delay between messages: {DELAY_SECONDS} seconds\n\n"
        "Reply with 'yes' to proceed or 'no' to cancel."
    )
    return CONFIRM


async def send_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Send the message to the target user with delays."""
    confirmation = update.message.text.strip().lower()
    
    if confirmation not in ["yes", "y"]:
        await update.message.reply_text(
            "❌ Operation cancelled. Use /start to try again."
        )
        return ConversationHandler.END
    
    username = context.user_data["username"]
    message = context.user_data["message"]
    
    await update.message.reply_text(
        f"🚀 Starting broadcast to @{username}...\n"
        f"Sending {MAX_MESSAGES} messages with {DELAY_SECONDS}s delay between each."
    )
    
    sent_count = 0
    failed_count = 0
    
    try:
        # Try to get user by username
        try:
            chat = await context.bot.get_chat(f"@{username}")
            chat_id = chat.id
        except Exception as e:
            logger.error(f"Failed to find user @{username}: {e}")
            await update.message.reply_text(
                f"❌ Could not find user @{username}.\n"
                "Please make sure the username is correct and the user has started a conversation with this bot."
            )
            return ConversationHandler.END
        
        # Send messages with delay
        for i in range(1, MAX_MESSAGES + 1):
            try:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=f"[{i}/{MAX_MESSAGES}] {message}"
                )
                sent_count += 1
                logger.info(f"Message {i}/{MAX_MESSAGES} sent to @{username}")
                
                # Update progress every 10 messages
                if i % 10 == 0:
                    await update.message.reply_text(
                        f"⏳ Progress: {i}/{MAX_MESSAGES} messages sent..."
                    )
                
                # Add delay between messages (except after the last one)
                if i < MAX_MESSAGES:
                    await asyncio.sleep(DELAY_SECONDS)
                    
            except Exception as e:
                logger.error(f"Failed to send message {i}: {e}")
                failed_count += 1
                continue
        
        # Send completion message
        await update.message.reply_text(
            "✅ Broadcast completed!\n\n"
            f"📊 Summary:\n"
            f"   • Total attempted: {MAX_MESSAGES}\n"
            f"   • Successfully sent: {sent_count}\n"
            f"   • Failed: {failed_count}\n\n"
            "Use /start to send another broadcast."
        )
        
    except Exception as e:
        logger.error(f"Error during broadcast: {e}")
        await update.message.reply_text(
            f"❌ An error occurred during broadcast: {str(e)}\n"
            "Please try again with /start"
        )
    
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel the conversation."""
    await update.message.reply_text(
        "❌ Operation cancelled. Use /start to begin again."
    )
    return ConversationHandler.END


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send help message."""
    await update.message.reply_text(
        "🤖 Broadcast Bot Help\n\n"
        "Commands:\n"
        "/start - Start a new broadcast\n"
        "/cancel - Cancel current operation\n"
        "/help - Show this help message\n\n"
        "How to use:\n"
        "1. Use /start to begin\n"
        "2. Enter your message\n"
        "3. Enter the target username\n"
        "4. Confirm to start sending\n\n"
        f"Note: Maximum {MAX_MESSAGES} messages per broadcast with {DELAY_SECONDS}s delay."
    )


def main() -> None:
    """Run the bot."""
    # Get token from environment variable
    token = os.environ.get("BOT_TOKEN")
    
    if not token:
        logger.error("BOT_TOKEN environment variable not set!")
        raise ValueError("BOT_TOKEN environment variable is required")
    
    # Create application
    application = Application.builder().token(token).build()
    
    # Add conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            MESSAGE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, collect_message),
            ],
            USERNAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, collect_username),
            ],
            CONFIRM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, send_messages),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("help", help_command))
    
    # Run the bot until stopped
    logger.info("Bot started successfully!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
