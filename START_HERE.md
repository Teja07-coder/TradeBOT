# 🚀 Quick Start Guide

## Your NewsAPI Key is Configured ✅

Your `.env` file has been created with:
- ✅ NEWSAPI_KEY: `9362eadb8d4d4be4a783ba0c807ec7d3`

## To Complete Setup

You need to add Telegram credentials (optional for testing):

1. Edit `.env` file:
   ```bash
   nano .env
   ```

2. Update these lines with your Telegram bot credentials:
   ```env
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   TELEGRAM_CHAT_ID=your_chat_id_here
   ```

## Run the Application

### Option 1: Using the Script (Easiest)

```bash
./run.sh
```

### Option 2: Manual Run

1. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

2. **Run Streamlit:**
   ```bash
   streamlit run app/main.py
   ```

3. **Open your browser:**
   ```
   http://localhost:8501
   ```

## What You'll See

1. **Main Page**: Dashboard with signal table
2. **Sidebar**: Watchlist, Run Now button, scheduler settings
3. **Ticker Details**: Click any ticker to see charts, news, fundamentals

## First Steps

1. Click **"Run Now"** button in the sidebar
2. Wait for analysis to complete
3. View signals in the table
4. Click on a ticker to see detailed analysis

## Need Help?

- Check logs: `tail -f app.log`
- Check database: `sqlite3 data/signals.db "SELECT * FROM signals;"`
- Read full docs: `README.md`

