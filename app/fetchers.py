"""
Data fetchers module - fetch OHLCV, fundamentals, and news
"""
import yfinance as yf
import pandas as pd
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
import time

from app.config import Config

logger = logging.getLogger(__name__)

def get_ohlcv(ticker: str, period: str = "6mo") -> Optional[pd.DataFrame]:
    """
    Fetch OHLCV data using yfinance
    
    Args:
        ticker: Stock ticker (e.g., 'TCS.NS')
        period: Period to fetch ('1mo', '3mo', '6mo', '1y', 'max')
    
    Returns:
        DataFrame with OHLCV data or None if fetch fails
    """
    try:
        logger.info(f"Fetching OHLCV for {ticker}")
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        
        if df.empty:
            logger.warning(f"No data returned for {ticker}")
            return None
        
        df.reset_index(inplace=True)
        logger.info(f"Fetched {len(df)} records for {ticker}")
        return df
        
    except Exception as e:
        logger.error(f"Error fetching OHLCV for {ticker}: {e}")
        return None

def get_fundamentals(ticker: str) -> Dict:
    """
    Fetch fundamental data - simplified version
    For production, consider using FinancialModelingPrep API or scraping screener.in
    
    Args:
        ticker: Stock ticker
    
    Returns:
        Dict with fundamental metrics or empty dict
    """
    try:
        logger.info(f"Fetching fundamentals for {ticker}")
        stock = yf.Ticker(ticker)
        info = stock.info
        
        fundamentals = {
            'market_cap': info.get('marketCap', 0) / 1e7,  # Convert to crores
            'pe_ratio': info.get('trailingPE'),
            'debt_equity': info.get('debtToEquity'),
            'revenue_growth': info.get('revenueGrowth'),
            'profit_margin': info.get('profitMargins'),
            'roe': info.get('returnOnEquity'),
            'sector': info.get('sector'),
            'industry': info.get('industry'),
        }
        
        logger.info(f"Fetched fundamentals for {ticker}: MarketCap={fundamentals.get('market_cap', 0)}")
        return fundamentals
        
    except Exception as e:
        logger.error(f"Error fetching fundamentals for {ticker}: {e}")
        return {}

def get_fundamentals_screener(ticker: str) -> Dict:
    """
    Alternative: Scrape fundamentals from screener.in
    Note: This is for educational purposes. Respect robots.txt and TOS.
    """
    # This is a placeholder for screener scraping
    # For now, we'll use yfinance info
    return get_fundamentals(ticker)

def get_news(ticker: str, days: int = 2) -> List[Dict]:
    """
    Fetch recent news headlines using NewsAPI
    
    Args:
        ticker: Stock ticker
        days: Number of days to look back
    
    Returns:
        List of news articles with title, url, publishedAt
    """
    if not Config.NEWSAPI_KEY:
        logger.warning("NEWSAPI_KEY not set, skipping news fetch")
        return []
    
    try:
        logger.info(f"Fetching news for {ticker}")
        
        # Extract company name from ticker for news search
        company_name = ticker.split('.')[0]
        
        # NewsAPI endpoint
        url = 'https://newsapi.org/v2/everything'
        
        # Calculate date
        from_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        params = {
            'q': company_name,
            'from': from_date,
            'sortBy': 'publishedAt',
            'language': 'en',
            'apiKey': Config.NEWSAPI_KEY,
            'pageSize': 10
        }
        
        headers = {'User-Agent': Config.SCRAPER_USER_AGENT}
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        articles = []
        if 'articles' in data:
            for article in data['articles']:
                articles.append({
                    'title': article.get('title', ''),
                    'url': article.get('url', ''),
                    'publishedAt': article.get('publishedAt', ''),
                    'source': article.get('source', {}).get('name', 'Unknown')
                })
        
        logger.info(f"Fetched {len(articles)} news articles for {ticker}")
        return articles
        
    except Exception as e:
        logger.error(f"Error fetching news for {ticker}: {e}")
        return []

def normalize_ticker(ticker: str) -> str:
    """
    Normalize ticker symbol to handle variations
    
    Args:
        ticker: Input ticker (e.g., 'TCS' or 'TCS.NS')
    
    Returns:
        Normalized ticker
    """
    ticker = ticker.strip().upper()
    
    # Add NSE suffix if not present and it's an Indian ticker
    if '.' not in ticker and not ticker.endswith('.BO'):
        ticker = f"{ticker}.NS"
    
    return ticker

def get_intraday_change_and_volume(ticker: str) -> Optional[Dict]:
    """
    Compute today's % change and volume spike vs 20-day average using yfinance
    Returns dict: { 'pct_change': float, 'volume_spike': float }
    """
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period="1mo")
        if df.empty or len(df) < 21:
            return None
        df = df.reset_index()
        last = df.iloc[-1]
        prev = df.iloc[-2]
        pct_change = (last['Close'] - prev['Close']) / prev['Close'] * 100.0 if prev['Close'] else 0.0
        avg_vol_20 = df['Volume'].tail(21).iloc[:-1].mean()
        volume_spike = (last['Volume'] / avg_vol_20) if avg_vol_20 else 0.0
        return { 'pct_change': pct_change, 'volume_spike': volume_spike, 'last_close': float(last['Close']) }
    except Exception as e:
        logger.error(f"Error computing intraday metrics for {ticker}: {e}")
        return None

def scan_trending_today(universe: Optional[List[str]] = None) -> List[Dict]:
    """
    Scan a universe for trending stocks based on % change and volume spike.
    Returns list of {ticker, pct_change, volume_spike, price}
    """
    results: List[Dict] = []
    tickers = universe or Config.NIFTY50
    for t in tickers:
        metrics = get_intraday_change_and_volume(t)
        if not metrics:
            continue
        if metrics['pct_change'] >= Config.TRENDING_MIN_CHANGE and metrics['volume_spike'] >= Config.VOLUME_SPIKE_MULTIPLIER:
            results.append({
                'ticker': t,
                'pct_change': round(metrics['pct_change'], 2),
                'volume_spike': round(metrics['volume_spike'], 2),
                'price': metrics['last_close']
            })
    # Sort by pct_change desc
    results.sort(key=lambda x: x['pct_change'], reverse=True)
    return results

