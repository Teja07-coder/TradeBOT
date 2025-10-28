"""
Notification module - Telegram alerts
"""
import logging
import pandas as pd
from typing import Dict, Optional

from app.config import Config
from app.db import get_last_alert, set_last_alert
from app.signals import get_signal_summary

logger = logging.getLogger(__name__)

def send_telegram(message: str) -> bool:
    """
    Send a message via Telegram bot
    
    Args:
        message: Message text to send
    
    Returns:
        True if sent successfully, False otherwise
    """
    if not Config.TELEGRAM_BOT_TOKEN or not Config.TELEGRAM_CHAT_ID:
        logger.warning("Telegram credentials not configured")
        return False
    
    try:
        from telegram import Bot
        
        bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
        
        # Telegram API has character limits
        # Split message if too long
        max_length = 4096
        if len(message) > max_length:
            parts = [message[i:i+max_length] for i in range(0, len(message), max_length)]
            for part in parts:
                bot.send_message(chat_id=Config.TELEGRAM_CHAT_ID, text=part)
        else:
            bot.send_message(chat_id=Config.TELEGRAM_CHAT_ID, text=message)
        
        logger.info("Telegram message sent successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error sending Telegram message: {e}")
        return False

def should_send_alert(ticker: str, signal: Dict) -> bool:
    """
    Check if an alert should be sent (deduplication logic)
    
    Args:
        ticker: Stock ticker
        signal: Signal dict
    
    Returns:
        True if alert should be sent
    """
    if not Config.ENABLE_ALERTS:
        return False
    
    action = signal.get('action', 'HOLD')
    price = signal.get('price', 0)
    
    # Don't send alerts for HOLD
    if action == 'HOLD':
        return False
    
    # Get last alert for this ticker
    last_alert = get_last_alert(ticker)
    
    if not last_alert:
        # First time alert
        return True
    
    # Check if action changed or price changed significantly (5%)
    last_action = last_alert.get('action')
    last_price = last_alert.get('price', 0)
    price_change_pct = abs((price - last_price) / last_price * 100) if last_price > 0 else 0
    
    if last_action != action or price_change_pct > 5:
        return True
    
    return False

def send_alert(ticker: str, signal: Dict) -> bool:
    """
    Send an alert if conditions are met (with deduplication)
    
    Args:
        ticker: Stock ticker
        signal: Signal dict
    
    Returns:
        True if alert was sent
    """
    if not should_send_alert(ticker, signal):
        logger.info(f"Skipping alert for {ticker} (deduplication or HOLD signal)")
        return False
    
    try:
        # Generate summary
        summary = get_signal_summary(ticker, signal)
        
        # Send via Telegram
        success = send_telegram(summary)
        
        if success:
            # Record that alert was sent
            set_last_alert(ticker, signal.get('action', 'HOLD'), signal.get('price', 0))
            logger.info(f"Alert sent for {ticker}")
        
        return success
        
    except Exception as e:
        logger.error(f"Error sending alert for {ticker}: {e}")
        return False

def send_telegram_formatted(ticker: str, signal: Dict) -> bool:
    """
    Send a nicely formatted Telegram message
    
    Args:
        ticker: Stock ticker
        signal: Signal dict
    
    Returns:
        True if sent successfully
    """
    action = signal.get('action', 'HOLD')
    score = signal.get('score', 0)
    price = signal.get('price', 0)
    reasons = signal.get('reasons', [])
    stop = signal.get('stop_price', 0)
    target = signal.get('target_price', 0)
    
    # Format message
    message = f"🔔 *{action}: {ticker}*\n\n"
    message += f"💰 *Price:* ₹{price:.2f}\n"
    message += f"📊 *Confidence:* {abs(score)}%\n\n"
    message += "*Reasons:*\n"
    
    for reason in reasons[:5]:
        emoji = "✅" if action == "BUY" else "❌" if action == "SELL" else "➡️"
        message += f"{emoji} {reason}\n"
    
    if stop > 0:
        message += f"\n🛑 *Stop (suggested):* ₹{stop:.2f}\n"
    if target > 0:
        message += f"🎯 *Target (optional):* ₹{target:.2f}\n"
    
    message += f"\n⏰ *Time:* {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M IST')}\n"
    
    return send_telegram(message)

