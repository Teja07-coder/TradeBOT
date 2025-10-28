"""
Signal generation module - rule engine for buy/sell signals
"""
import pandas as pd
import logging
from typing import Dict, List, Tuple

from app.config import Config
from app.indicators import compute_all_indicators, get_latest_values, calculate_stop_loss, calculate_target

logger = logging.getLogger(__name__)

def passes_fundamental_filters(fundamentals: Dict, config: type(Config)) -> Tuple[bool, List[str]]:
    """
    Check if a stock passes fundamental filters
    
    Args:
        fundamentals: Dict with fundamental data
        config: Config class
    
    Returns:
        Tuple of (passes, reasons)
    """
    reasons = []
    
    try:
        # Check market cap
        market_cap = fundamentals.get('market_cap', 0)
        if market_cap < config.MIN_MARKET_CAP:
            reasons.append(f"Market cap too low: ₹{market_cap:.0f} cr (min: ₹{config.MIN_MARKET_CAP} cr)")
        
        # Check debt-equity ratio
        debt_equity = fundamentals.get('debt_equity', 0)
        if debt_equity and debt_equity > config.MAX_DEBT_EQUITY:
            reasons.append(f"Debt-to-equity too high: {debt_equity:.2f} (max: {config.MAX_DEBT_EQUITY})")
        
        # Check P/E ratio (reasonable range)
        pe_ratio = fundamentals.get('pe_ratio', 0)
        if pe_ratio and (pe_ratio > 30 or pe_ratio < 0):
            reasons.append(f"P/E ratio out of range: {pe_ratio:.2f}")
        
        passes = len(reasons) == 0
        return passes, reasons
        
    except Exception as e:
        logger.error(f"Error checking fundamental filters: {e}")
        return False, [f"Error in fundamental check: {str(e)}"]

def generate_signal(ticker: str, ohlcv_df: pd.DataFrame, fundamentals: Dict, news: List[Dict]) -> Dict:
    """
    Generate buy/sell signal based on technical and fundamental analysis
    
    Args:
        ticker: Stock ticker
        ohlcv_df: OHLCV DataFrame
        fundamentals: Fundamental data dict
        news: List of news articles
    
    Returns:
        Dict with signal details (action, score, reasons, etc.)
    """
    try:
        if ohlcv_df.empty or len(ohlcv_df) < 50:
            return {
                'action': 'HOLD',
                'score': 0,
                'reasons': ['Insufficient historical data'],
                'price': 0,
                'stop_price': 0,
                'target_price': 0
            }
        
        # Compute indicators
        indicators = compute_all_indicators(ohlcv_df)
        
        if not indicators:
            return {
                'action': 'HOLD',
                'score': 0,
                'reasons': ['Unable to compute indicators'],
                'price': ohlcv_df['Close'].iloc[-1] if not ohlcv_df.empty else 0,
                'stop_price': 0,
                'target_price': 0
            }
        
        # Get latest values
        latest = get_latest_values(ohlcv_df, indicators)
        price = latest.get('price', ohlcv_df['Close'].iloc[-1])
        
        sma_20_current = latest.get('sma_20', 0)
        sma_50_current = latest.get('sma_50', 0)
        rsi = latest.get('rsi_14', 50)
        atr = latest.get('atr_14', 0)
        
        # Check fundamental filters
        fund_passes, fund_reasons = passes_fundamental_filters(fundamentals, Config)
        
        reasons = []
        buy_signals = 0
        sell_signals = 0
        
        # Technical signals
        if fund_passes:
            # Buy conditions
            if price > sma_50_current:
                buy_signals += 1
                reasons.append("Price above SMA50")
            
            if sma_20_current > sma_50_current:
                buy_signals += 1
                reasons.append("SMA20 > SMA50")
            
            # Check if SMA20 is rising (compare with previous value)
            if len(ohlcv_df) > 1 and sma_20_current > indicators['sma_20'].iloc[-2]:
                buy_signals += 1
                reasons.append("SMA20 trending up")
            
            if rsi < 70 and rsi > 30:
                buy_signals += 1
                reasons.append(f"RSI healthy ({rsi:.1f})")
            
            # Sell conditions
            if rsi > 80:
                sell_signals += 1
                reasons.append(f"RSI overbought ({rsi:.1f})")
            
            # Check if SMA20 crosses below SMA50 (death cross)
            if len(ohlcv_df) > 1:
                sma_20_prev = indicators['sma_20'].iloc[-2]
                sma_50_prev = indicators['sma_50'].iloc[-2]
                if sma_20_prev > sma_50_prev and sma_20_current <= sma_50_current:
                    sell_signals += 1
                    reasons.append("SMA20 crosses below SMA50 (death cross)")
            
            if rsi < 30:
                sell_signals += 1
                reasons.append(f"RSI oversold ({rsi:.1f})")
        else:
            reasons.extend(fund_reasons)
        
        # Determine action based on signal strength
        if fund_passes and buy_signals >= 3 and sell_signals == 0:
            action = 'BUY'
            score = min(100, buy_signals * 25)
        elif sell_signals >= 2:
            action = 'SELL'
            score = -min(100, sell_signals * 30)
        else:
            action = 'HOLD'
            score = 0
        
        # Calculate stop loss and target
        stop_price = calculate_stop_loss(price, atr) if atr else price * 0.95
        target_price = calculate_target(price, atr) if atr else price * 1.10
        
        return {
            'action': action,
            'score': score,
            'reasons': reasons or ['No clear signal'],
            'price': price,
            'stop_price': stop_price,
            'target_price': target_price
        }
        
    except Exception as e:
        logger.error(f"Error generating signal for {ticker}: {e}")
        return {
            'action': 'HOLD',
            'score': 0,
            'reasons': [f'Error: {str(e)}'],
            'price': ohlcv_df['Close'].iloc[-1] if not ohlcv_df.empty else 0,
            'stop_price': 0,
            'target_price': 0
        }

def get_signal_summary(ticker: str, signal: Dict) -> str:
    """
    Generate a human-readable summary of the signal
    
    Args:
        ticker: Stock ticker
        signal: Signal dict
    
    Returns:
        Formatted string summary
    """
    action = signal.get('action', 'HOLD')
    score = signal.get('score', 0)
    price = signal.get('price', 0)
    reasons = signal.get('reasons', [])
    stop = signal.get('stop_price', 0)
    target = signal.get('target_price', 0)
    
    summary = f"{action}: {ticker}\n"
    summary += f"Price: ₹{price:.2f}\n"
    summary += f"Confidence: {abs(score)}%\n"
    summary += "\nReasons:\n"
    
    for reason in reasons[:5]:  # Limit to first 5 reasons
        summary += f" - {reason}\n"
    
    if stop > 0:
        summary += f"\nStop (suggested): ₹{stop:.2f}\n"
    if target > 0:
        summary += f"Target (optional): ₹{target:.2f}\n"
    
    summary += f"\nTime: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M IST')}\n"
    
    return summary

