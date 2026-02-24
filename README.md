# Telegram Broadcast Bot

A Telegram bot that broadcasts messages to a specified user with configurable delays and limits.

## Features

- 📨 Collects message content from the user
- 👤 Sends to a specified Telegram username
- 🔢 Maximum 50 messages per broadcast
- ⏱️ 10-second delay between each message
- ✅ Confirmation message after completion
- 📊 Progress updates every 10 messages

## Setup Instructions

### 1. Create a Telegram Bot

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Use `/newbot` command
3. Follow instructions to create your bot
4. Copy the bot token (you'll need it for deployment)

### 2. Deploy on Render

#### Option A: Using render.yaml (Recommended)

1. Push this code to a Git repository (GitHub, GitLab, etc.)
2. In Render dashboard, click "New +" → "Blueprint"
3. Connect your repository
4. Render will automatically detect the `render.yaml` configuration

#### Option B: Manual Setup

1. In Render dashboard, click "New +" → "Background Worker"
2. Connect your repository
3. Set the following:
   - **Runtime**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
4. Add environment variable:
   - **Key**: `BOT_TOKEN`
   - **Value**: Your bot token from BotFather

### 3. Environment Variables

Set this environment variable in your Render dashboard:

| Variable | Description | Required |
|----------|-------------|----------|
| `BOT_TOKEN` | Your Telegram bot token from BotFather | Yes |

## Usage

1. Start a conversation with your bot on Telegram
2. Send `/start` command
3. Enter your message
4. Enter the target username (with or without @)
5. Confirm to start broadcasting

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Start a new broadcast |
| `/cancel` | Cancel current operation |
| `/help` | Show help message |

## Important Notes

- The target user must have started a conversation with the bot before receiving messages
- The bot uses Telegram's polling method (suitable for Render's free tier)
- Messages are sent sequentially with a 10-second delay to avoid rate limits
- Progress updates are sent every 10 messages

## File Structure

```
telegram_bot/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
├── render.yaml         # Render deployment config
└── README.md          # This file
```

## Customization

To change the message limit or delay, edit these constants in `bot.py`:

```python
MAX_MESSAGES = 50      # Change this for different limit
DELAY_SECONDS = 10     # Change this for different delay
```

## Troubleshooting

**Bot doesn't respond:**
- Check that `BOT_TOKEN` is set correctly in environment variables
- Check Render logs for errors

**Messages not delivered:**
- Ensure the target user has messaged the bot at least once
- Verify the username is correct
- Check that the bot hasn't been blocked by the target user

**Rate limit errors:**
- The 10-second delay helps avoid rate limits
- If you still get errors, increase `DELAY_SECONDS`
