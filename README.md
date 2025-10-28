# Swing Trading Assistant (MVP)

A lightweight swing-trading assistant with automated signal generation, technical analysis, fundamental screening, and Telegram alerts. Built with Python, Streamlit, and SQLite.

## 🎯 Features

- **Automated Signal Generation**: Technical indicators (SMA, RSI, MACD, ATR) + fundamental filters
- **Real-time Data**: Fetches OHLCV data via yfinance
- **News Integration**: Recent company news via NewsAPI
- **Telegram Alerts**: Get notified of BUY/SELL signals
- **Scheduled Monitoring**: Runs analysis every N minutes (configurable)
- **Interactive Web UI**: Streamlit dashboard to view signals, charts, and details
- **SQLite Storage**: Persists all signals and history locally

## 📋 Requirements

- Python 3.10+
- NewsAPI key (free tier available)
- Telegram bot token (create via [@BotFather](https://t.me/botfather))

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd swing-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file from the sample:

```bash
cp sample.env .env
```

Edit `.env` with your credentials:

```env
NEWSAPI_KEY=your_newsapi_key_here
TELEGRAM_BOT_TOKEN=123456:ABCDEF...
TELEGRAM_CHAT_ID=987654321
WATCHLIST=TCS.NS,INFY.NS,RELIANCE.NS,HDFCBANK.NS
SCHEDULER_INTERVAL_MINUTES=120
DB_PATH=./data/signals.db
```

**Getting API Keys:**

1. **NewsAPI**: Get free API key from [newsapi.org](https://newsapi.org/)
2. **Telegram Bot**: 
   - Message [@BotFather](https://t.me/botfather) on Telegram
   - Send `/newbot` and follow instructions
   - Copy the bot token
   - Start your bot and send a message
   - Visit `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` to get your chat ID

### 3. Run the Application

```bash
streamlit run app/main.py
```

Open your browser at `http://localhost:8501`

## 🐳 Docker Deployment

### Build and Run with Docker

```bash
# Build image
docker build -t swing-bot:latest .

# Run container
docker run --env-file .env -p 8501:8501 swing-bot:latest
```

### Docker Compose (Recommended)

```bash
docker-compose up -d
```

View logs:
```bash
docker-compose logs -f
```

## 📊 How to Use

### Main Dashboard

1. **Update Watchlist**: Enter comma-separated tickers in the sidebar
2. **Run Now**: Click to analyze all tickers immediately
3. **Configure Schedule**: Set interval in minutes for automatic runs
4. **View Signals**: See BUY/SELL/HOLD signals for each ticker
5. **Ticker Details**: Click on any ticker to view chart, fundamentals, and news

### Understanding Signals

**BUY Signal** (Score: 50-100):
- Price above SMA50
- SMA20 > SMA50 and trending up
- RSI between 30-70 (healthy)
- Fundamentals pass filters

**SELL Signal** (Score: -100 to -50):
- RSI > 80 (overbought)
- SMA20 crosses below SMA50 (death cross)
- Weak technical setup

**HOLD Signal** (Score: 0):
- No clear directional signal
- Waiting for confirmation

### Signal Components

- **Price**: Current market price
- **Stop Loss**: Suggested stop price (ATR-based)
- **Target**: Suggested target price (risk-reward based)
- **Confidence**: Signal strength (-100 to +100)
- **Reasons**: Why this signal was generated

## 🔧 Configuration

Edit `.env` to customize:

| Variable | Description | Default |
|----------|-------------|---------|
| `WATCHLIST` | Comma-separated tickers | TCS.NS,INFY.NS,... |
| `SCHEDULER_INTERVAL_MINUTES` | Auto-run interval | 120 |
| `NEWSAPI_KEY` | News API key | - |
| `TELEGRAM_BOT_TOKEN` | Bot token | - |
| `TELEGRAM_CHAT_ID` | Your chat ID | - |
| `ENABLE_ALERTS` | Enable Telegram alerts | true |

### Signal Rules (config.py)

You can modify the rules in `app/config.py`:

```python
MIN_MARKET_CAP = 10000  # Minimum market cap (crores)
MAX_DEBT_EQUITY = 2.0   # Max debt-to-equity ratio
RSI_OVERSOLD = 30        # RSI oversold threshold
RSI_OVERBOUGHT = 70      # RSI overbought threshold
```

## 📁 Project Structure

```
swing-bot/
├── app/
│   ├── main.py          # Streamlit UI + Scheduler
│   ├── config.py        # Configuration & env vars
│   ├── db.py            # SQLite database helpers
│   ├── fetchers.py      # Data fetching (yfinance, news)
│   ├── indicators.py    # Technical indicators
│   ├── signals.py       # Signal generation logic
│   ├── notifier.py      # Telegram alerts
│   └── utils.py         # Utility functions
├── data/
│   └── signals.db       # SQLite database (auto-created)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🗄️ Database

The SQLite database (`data/signals.db`) contains:

- **signals**: All generated signals
- **runs**: Execution history
- **last_alerts**: Last sent alerts (for deduplication)

Query example:
```bash
sqlite3 data/signals.db "SELECT * FROM signals ORDER BY timestamp DESC LIMIT 10;"
```

## 📝 Runbook

### How to Stop Scheduler
- Remove job via UI: Update Schedule → Set to high value
- Or comment out scheduler startup in `main.py`

### How to Update Watchlist
1. Edit `.env` file: `WATCHLIST=TCS.NS,INFY.NS,...`
2. Restart application
3. Or use UI: Sidebar → Update Watchlist

### How to Change Rules
Edit `app/config.py` and modify threshold values.

### How to View Logs
```bash
tail -f app.log
```

### How to Clear Database
```bash
rm data/signals.db
# App will recreate on next run
```

## 🚢 Deployment Options

### Option A: Streamlit Cloud (Simplest)

1. Push code to GitHub (public or private with access)
2. Go to [streamlit.cloud](https://streamlit.io/cloud)
3. Connect repo and deploy
4. Add secrets for env vars in dashboard

### Option B: Railway / Render

1. Connect GitHub repo
2. Set environment variables in dashboard
3. Deploy (auto-detects Dockerfile)

### Option C: VPS (DigitalOcean, AWS, etc.)

#### Via Docker:
```bash
# SSH into VPS
ssh user@your-vps

# Clone repo
git clone <your-repo-url>
cd swing-bot

# Build and run
docker-compose up -d
```

#### Via systemd (no Docker):
```bash
# Create systemd service: /etc/systemd/system/swing-bot.service
[Unit]
Description=Swing Trading Assistant
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/swing-bot
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/streamlit run app/main.py --server.port=8501
Restart=always

[Install]
WantedBy=multi-user.target

# Enable and start
sudo systemctl enable swing-bot
sudo systemctl start swing-bot
```

Access: `http://your-vps-ip:8501`

## 🧪 Testing

### Acceptance Criteria

Run these tests to verify installation:

1. **App Runs Locally**
   ```bash
   streamlit run app/main.py
   # Should open at localhost:8501
   ```

2. **Signals Generate**
   - Set watchlist in UI
   - Click "Run Now"
   - Verify signals appear in table

3. **Database Storage**
   ```bash
   sqlite3 data/signals.db "SELECT COUNT(*) FROM signals;"
   # Should show inserted records
   ```

4. **Telegram Alert**
   - Click "Run Now" with alert-enabled ticker
   - Verify message received on Telegram

5. **Scheduler**
   - Set interval to 1 minute
   - Wait and verify new signals appear automatically

### Manual Testing Checklist

- [x] App runs without errors
- [x] Watchlist accepts comma-separated input
- [x] "Run Now" button triggers analysis
- [x] Signals table displays results
- [x] Ticker detail view shows chart
- [x] Telegram message received for BUY/SELL
- [x] Scheduler runs automatically
- [x] Database persists signals

## 🔒 Security & Legal Notes

1. **API Keys**: Never commit `.env` to source control
2. **Scraping**: If using screener.in, respect robots.txt and terms of service
3. **Disclaimer**: This tool is for decision support only. Do not auto-execute trades without manual confirmation. Always conduct your own research.
4. **Backtesting**: Test strategies on historical data before live use

## 🛠️ Troubleshooting

### Issue: "Module not found"
```bash
pip install -r requirements.txt
```

### Issue: Telegram alerts not working
- Verify bot token is correct
- Verify chat ID is correct (get from getUpdates API)
- Check bot is started (send /start to your bot)

### Issue: News API errors
- Verify NewsAPI key is valid
- Check free tier limits (500 requests/day)
- Add error handling in `fetchers.py`

### Issue: Database locked
- Only one instance should access SQLite
- Use proper locking or switch to PostgreSQL for production

### Issue: Scheduler not running
- Check logs: `tail -f app.log`
- Verify APScheduler is started
- Check background job is registered

## 📈 Future Enhancements

- [ ] Add more indicators (Bollinger Bands, Stochastic)
- [ ] Backtesting module
- [ ] Paper trading integration
- [ ] Email alerts (SendGrid)
- [ ] Webhook integration for brokers
- [ ] Multi-timeframe analysis
- [ ] Portfolio tracking
- [ ] CSV export of signals
- [ ] Alert configuration per ticker

## 📄 License

MIT License - Feel free to use and modify as needed.

## 🤝 Contributing

Contributions welcome! Please create issues for bugs or feature requests.

## 📞 Support

For issues or questions:
1. Check logs: `tail -f app.log`
2. Review this README
3. Open GitHub issue

---

**Happy Trading! 📈**

Remember: Past performance is not indicative of future results. Always do your own research and never invest more than you can afford to lose.

