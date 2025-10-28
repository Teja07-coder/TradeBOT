"""
Database module - SQLite helpers for storing signals and run history
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional
import logging

from app.config import Config

logger = logging.getLogger(__name__)

def get_db_connection():
    """Get SQLite connection, creating directory if needed"""
    db_dir = os.path.dirname(Config.DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
    
    conn = sqlite3.connect(Config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Signals table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            action TEXT NOT NULL,
            score INTEGER,
            reasons TEXT,
            price REAL,
            stop_price REAL,
            target_price REAL,
            timestamp TEXT NOT NULL,
            UNIQUE(ticker, timestamp)
        )
    ''')
    
    # Run history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            status TEXT,
            ticker TEXT,
            error TEXT
        )
    ''')
    
    # Last sent alerts (for deduplication)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS last_alerts (
            ticker TEXT PRIMARY KEY,
            action TEXT,
            timestamp TEXT,
            price REAL
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("Database initialized at %s", Config.DB_PATH)

def save_signal(ticker: str, signal: Dict) -> bool:
    """Save a signal to the database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Convert reasons list to string if it's a list
        reasons = signal.get('reasons')
        if isinstance(reasons, list):
            reasons = '; '.join(reasons) if reasons else ''
        elif reasons is None:
            reasons = ''
        
        cursor.execute('''
            INSERT OR IGNORE INTO signals 
            (ticker, action, score, reasons, price, stop_price, target_price, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            ticker,
            signal.get('action') or '',
            signal.get('score') or 0,
            reasons or '',
            signal.get('price') or 0.0,
            signal.get('stop_price') or 0.0,
            signal.get('target_price') or 0.0,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error saving signal for {ticker}: {e}")
        return False

def get_latest_signal(ticker: str) -> Optional[Dict]:
    """Get the latest signal for a ticker"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM signals 
            WHERE ticker = ? 
            ORDER BY timestamp DESC 
            LIMIT 1
        ''', (ticker,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    except Exception as e:
        logger.error(f"Error getting latest signal for {ticker}: {e}")
        return None

def get_all_signals(limit: int = 100) -> List[Dict]:
    """Get all signals ordered by timestamp"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM signals 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    except Exception as e:
        logger.error(f"Error getting all signals: {e}")
        return []

def clear_signals():
    """Delete all signals from the database (useful for resetting UI)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM signals')
        conn.commit()
        conn.close()
        logger.info("All signals cleared from database")
    except Exception as e:
        logger.error(f"Error clearing signals: {e}")

def get_signals_for_ticker(ticker: str, limit: int = 50) -> List[Dict]:
    """Get all signals for a specific ticker"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM signals 
            WHERE ticker = ?
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (ticker, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    except Exception as e:
        logger.error(f"Error getting signals for {ticker}: {e}")
        return []

def save_run(status: str, ticker: Optional[str] = None, error: Optional[str] = None):
    """Save run history"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO runs (timestamp, status, ticker, error)
            VALUES (?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            status,
            ticker,
            error
        ))
        
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Error saving run: {e}")

def get_last_run_timestamp() -> Optional[str]:
    """Get the timestamp of the last successful run"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT timestamp FROM runs 
            WHERE status = 'success'
            ORDER BY timestamp DESC 
            LIMIT 1
        ''')
        
        row = cursor.fetchone()
        conn.close()
        
        return row[0] if row else None
    except Exception as e:
        logger.error(f"Error getting last run timestamp: {e}")
        return None

def set_last_alert(ticker: str, action: str, price: float):
    """Record the last alert sent for a ticker (for deduplication)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO last_alerts (ticker, action, timestamp, price)
            VALUES (?, ?, ?, ?)
        ''', (
            ticker,
            action,
            datetime.now().isoformat(),
            price
        ))
        
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Error setting last alert for {ticker}: {e}")

def get_last_alert(ticker: str) -> Optional[Dict]:
    """Get the last alert sent for a ticker"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM last_alerts 
            WHERE ticker = ?
        ''', (ticker,))
        
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    except Exception as e:
        logger.error(f"Error getting last alert for {ticker}: {e}")
        return None

