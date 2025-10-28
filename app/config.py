"""
Configuration module - loads environment variables and provides defaults
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration"""
    
    # API Keys
    NEWSAPI_KEY = os.getenv('NEWSAPI_KEY', '')
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
    
    # Watchlist (comma-separated tickers)
    WATCHLIST_STR = os.getenv('WATCHLIST', 'TCS.NS,INFY.NS,RELIANCE.NS,HDFCBANK.NS,ICICIBANK.NS')
    WATCHLIST = [ticker.strip() for ticker in WATCHLIST_STR.split(',') if ticker.strip()]
    
    # Scheduler
    SCHEDULER_INTERVAL_MINUTES = int(os.getenv('SCHEDULER_INTERVAL_MINUTES', '120'))
    
    # Database
    DB_PATH = os.getenv('DB_PATH', './data/signals.db')
    
    # Scraping
    SCRAPER_USER_AGENT = os.getenv('SCRAPER_USER_AGENT', 'Mozilla/5.0 (compatible; ScannerBot/1.0)')
    
    # Signal Rules Configuration
    MIN_MARKET_CAP = 10000  # in crores
    MAX_DEBT_EQUITY = 2.0
    SMA_SHORT_WINDOW = 20
    SMA_LONG_WINDOW = 50
    RSI_WINDOW = 14
    RSI_OVERSOLD = 30
    RSI_OVERBOUGHT = 70
    
    # Alerts
    ENABLE_ALERTS = os.getenv('ENABLE_ALERTS', 'true').lower() == 'true'

    # Trending scanner config
    TRENDING_MIN_CHANGE = float(os.getenv('TRENDING_MIN_CHANGE', '1.5'))  # % change threshold for trending
    VOLUME_SPIKE_MULTIPLIER = float(os.getenv('VOLUME_SPIKE_MULTIPLIER', '1.5'))  # x times 20-day avg

    # Static universe (subset) for India markets (NIFTY50 core tickers)
    NIFTY50 = [
        'RELIANCE.NS','TCS.NS','INFY.NS','HDFCBANK.NS','ICICIBANK.NS','BHARTIARTL.NS','HINDUNILVR.NS',
        'KOTAKBANK.NS','ITC.NS','LT.NS','SBIN.NS','ASIANPAINT.NS','BAJFINANCE.NS','ADANIENT.NS','ONGC.NS',
        'POWERGRID.NS','SUNPHARMA.NS','MARUTI.NS','TITAN.NS','AXISBANK.NS','WIPRO.NS','ULTRACEMCO.NS',
        'NTPC.NS','NESTLEIND.NS','M&M.NS','BAJAJFINSV.NS','JSWSTEEL.NS','HCLTECH.NS','TATASTEEL.NS',
        'HDFCLIFE.NS','GRASIM.NS','DRREDDY.NS','COALINDIA.NS','ADANIPORTS.NS','BPCL.NS','BRITANNIA.NS',
        'HEROMOTOCO.NS','EICHERMOT.NS','TATAMOTORS.NS','TECHM.NS','DIVISLAB.NS','HINDALCO.NS','CIPLA.NS',
        'BAJAJ-AUTO.NS','UPL.NS','SHREECEM.NS','SBILIFE.NS','TATACONSUM.NS','APOLLOHOSP.NS','LTIM.NS'
    ]

