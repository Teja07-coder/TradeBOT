# Quick Setup Guide

## Step-by-Step Setup for Non-Developers

### Prerequisites
- Python 3.10 or higher installed
- Internet connection
- Telegram account

### 1. Get API Keys

#### NewsAPI
1. Go to https://newsapi.org/
2. Sign up for free account
3. Copy your API key from dashboard

#### Telegram Bot
1. Open Telegram app
2. Search for @BotFather
3. Send message: `/newbot`
4. Follow prompts to name your bot
5. Copy the bot token (looks like: `123456:ABC-DEF...`)
6. Send a message to your new bot
7. Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
8. Find "chat":{"id":987654321} - that's your chat ID

### 2. Install the Application

**Option A: Using the quick start script (Recommended)**

```bash
# On Mac/Linux
./run.sh

# On Windows, use Git Bash or run:
python -m venv venv
venv\Scripts\activate  # On PowerShell
pip install -r requirements.txt
```

**Option B: Manual installation**

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp sample.env .env

# Edit .env with your keys
nano .env  # or use any text editor
```

### 3. Configure Environment

Edit `.env` file with your credentials:

```env
NEWSAPI_KEY=paste_your_key_here
TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
TELEGRAM_CHAT_ID=987654321
WATCHLIST=TCS.NS,INFY.NS,RELIANCE.NS,HDFCBANK.NS
```

### 4. Run the Application

```bash
# If using virtual environment
source venv/bin/activate  # Only if not already activated
streamlit run app/main.py

# Or use the script
./run.sh
```

The app will open automatically at `http://localhost:8501`

### 5. First Use

1. In the sidebar, verify your watchlist
2. Click "Run Now" button
3. Wait for signals to appear in the table
4. Check your Telegram for BUY/SELL alerts
5. Click on any ticker to see detailed analysis

### 6. Configure Scheduler

- In sidebar, set "Schedule Interval" (in minutes)
- Default: 120 minutes (2 hours)
- For testing: set to 1 minute
- Click "Update Schedule"

### 7. Verify Everything Works

**Check signals table**:
- Should show BUY/SELL/HOLD for each ticker
- Click on ticker to see details

**Check Telegram**:
- Should receive alert messages
- Format: Ticker, Price, Confidence, Reasons

**Check database**:
```bash
# View all signals
sqlite3 data/signals.db "SELECT * FROM signals;"

# Count signals
sqlite3 data/signals.db "SELECT COUNT(*) FROM signals;"
```

## Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "NEWSAPI_KEY not found"
- Check `.env` file exists
- Check key is correct
- Verify key is not in quotes

### "Telegram alerts not working"
- Verify bot token is correct (should start with numbers)
- Verify chat ID is correct (should be numbers)
- Send `/start` to your bot first
- Check logs: `tail -f app.log`

### "Database locked"
- Only one instance should run
- Stop other instances
- Delete data/signals.db if corrupted

## Next Steps

1. **Monitor regularly**: Check signals every few hours
2. **Adjust watchlist**: Add stocks you're interested in
3. **Review signals**: Always do your own research
4. **Test alerts**: Run "Run Now" to trigger test alerts
5. **Backtest**: Review past signals to assess accuracy

## Deployment (Optional)

### Deploy to Streamlit Cloud

1. Push code to GitHub
2. Go to share.streamlit.io
3. Deploy app
4. Add secrets in dashboard

### Deploy with Docker

```bash
docker-compose up -d
```

See README.md for more deployment options.

## Support

- Check logs: `tail -f app.log`
- Review README.md for detailed documentation
- Check file structure matches expected layout

---

Happy Trading! 📈

