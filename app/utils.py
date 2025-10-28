"""
Utility functions - logging helpers, ticker normalization, etc.
"""
import logging
import os
from datetime import datetime
from typing import List

# Configure logging
def setup_logging(log_file: str = 'app.log'):
    """Setup logging configuration"""
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized to {log_file}")
    return logger

def normalize_ticker(ticker: str) -> str:
    """
    Normalize ticker symbol
    
    Args:
        ticker: Input ticker
    
    Returns:
        Normalized ticker
    """
    ticker = ticker.strip().upper()
    if '.' not in ticker and not ticker.endswith('.BO'):
        ticker = f"{ticker}.NS"
    return ticker

def normalize_watchlist(watchlist_str: str) -> List[str]:
    """
    Normalize watchlist string to list of tickers
    
    Args:
        watchlist_str: Comma-separated ticker string
    
    Returns:
        List of normalized tickers
    """
    tickers = [t.strip() for t in watchlist_str.split(',') if t.strip()]
    return [normalize_ticker(t) for t in tickers]

def format_currency(value: float, currency: str = '₹') -> str:
    """
    Format currency value
    
    Args:
        value: Numeric value
        currency: Currency symbol
    
    Returns:
        Formatted string
    """
    if value >= 1e7:
        return f"{currency}{value/1e7:.2f} Cr"
    elif value >= 1e5:
        return f"{currency}{value/1e5:.2f} L"
    elif value >= 1e3:
        return f"{currency}{value/1e3:.2f} K"
    else:
        return f"{currency}{value:.2f}"

def format_percentage(value: float) -> str:
    """Format percentage value"""
    return f"{value:.2f}%"

def format_date(timestamp: str) -> str:
    """Format timestamp to readable date"""
    try:
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime('%Y-%m-%d %H:%M')
    except:
        return timestamp

