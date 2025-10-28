"""
Technical indicators module - compute SMA, RSI, MACD, ATR
"""
import pandas as pd
import numpy as np
import logging
from typing import Dict

from ta.trend import SMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange

logger = logging.getLogger(__name__)

def sma(df: pd.DataFrame, window: int, column: str = 'Close') -> pd.Series:
    """
    Calculate Simple Moving Average
    
    Args:
        df: DataFrame with OHLCV data
        window: Period for SMA
        column: Column to calculate SMA on (default: 'Close')
    
    Returns:
        Series with SMA values
    """
    try:
        indicator = SMAIndicator(close=df[column], window=window)
        return indicator.sma_indicator()
    except Exception as e:
        logger.error(f"Error calculating SMA{window}: {e}")
        return pd.Series()

def rsi(df: pd.DataFrame, window: int = 14, column: str = 'Close') -> pd.Series:
    """
    Calculate Relative Strength Index
    
    Args:
        df: DataFrame with OHLCV data
        window: Period for RSI (default: 14)
        column: Column to calculate RSI on (default: 'Close')
    
    Returns:
        Series with RSI values
    """
    try:
        indicator = RSIIndicator(close=df[column], window=window)
        return indicator.rsi()
    except Exception as e:
        logger.error(f"Error calculating RSI{window}: {e}")
        return pd.Series()

def macd(df: pd.DataFrame, slow: int = 26, fast: int = 12, signal: int = 9) -> Dict:
    """
    Calculate MACD (Moving Average Convergence Divergence)
    
    Args:
        df: DataFrame with OHLCV data
        slow: Slow EMA period
        fast: Fast EMA period
        signal: Signal line period
    
    Returns:
        Dict with macd, signal, and histogram values
    """
    try:
        macd_obj = MACD(
            close=df['Close'],
            window_slow=slow,
            window_fast=fast,
            window_sign=signal
        )
        
        return {
            'macd': macd_obj.macd(),
            'signal': macd_obj.macd_signal(),
            'histogram': macd_obj.macd_diff()
        }
    except Exception as e:
        logger.error(f"Error calculating MACD: {e}")
        return {'macd': pd.Series(), 'signal': pd.Series(), 'histogram': pd.Series()}

def atr(df: pd.DataFrame, window: int = 14) -> pd.Series:
    """
    Calculate Average True Range
    
    Args:
        df: DataFrame with OHLCV data
        window: Period for ATR (default: 14)
    
    Returns:
        Series with ATR values
    """
    try:
        indicator = AverageTrueRange(
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            window=window
        )
        return indicator.average_true_range()
    except Exception as e:
        logger.error(f"Error calculating ATR{window}: {e}")
        return pd.Series()

def compute_all_indicators(df: pd.DataFrame) -> Dict:
    """
    Compute all technical indicators for a dataframe
    
    Args:
        df: DataFrame with OHLCV data
    
    Returns:
        Dict containing all computed indicators
    """
    if df.empty or len(df) < 50:
        logger.warning("Insufficient data to compute indicators")
        return {}
    
    try:
        indicators = {
            'sma_20': sma(df, 20),
            'sma_50': sma(df, 50),
            'rsi_14': rsi(df, 14),
            'macd': macd(df),
            'atr_14': atr(df, 14)
        }
        
        logger.info("Computed all indicators successfully")
        return indicators
        
    except Exception as e:
        logger.error(f"Error computing indicators: {e}")
        return {}

def get_latest_values(df: pd.DataFrame, indicators: Dict) -> Dict:
    """
    Get the latest (most recent) indicator values
    
    Args:
        df: DataFrame with OHLCV data
        indicators: Dict of indicator Series
    
    Returns:
        Dict with latest indicator values
    """
    latest = {
        'price': df['Close'].iloc[-1] if not df.empty else 0,
        'volume': df['Volume'].iloc[-1] if not df.empty else 0,
    }
    
    # Add latest values for each indicator
    for key, series in indicators.items():
        if isinstance(series, dict):
            # Handle MACD (dict of Series)
            latest[key] = {}
            for sub_key, sub_series in series.items():
                if not sub_series.empty:
                    latest[key][sub_key] = sub_series.iloc[-1]
        elif not series.empty:
            latest[key] = series.iloc[-1]
    
    return latest

def calculate_stop_loss(price: float, atr: float, atr_multiplier: float = 2.0) -> float:
    """
    Calculate stop loss price using ATR
    
    Args:
        price: Current price
        atr: ATR value
        atr_multiplier: Multiplier for ATR (default: 2.0)
    
    Returns:
        Stop loss price
    """
    return price - (atr * atr_multiplier)

def calculate_target(price: float, atr: float, risk_reward_ratio: float = 2.0, atr_multiplier: float = 2.0) -> float:
    """
    Calculate target price based on risk-reward ratio
    
    Args:
        price: Current price
        atr: ATR value
        risk_reward_ratio: Risk-reward ratio (default: 2.0)
        atr_multiplier: Multiplier for ATR (default: 2.0)
    
    Returns:
        Target price
    """
    risk = atr * atr_multiplier
    reward = risk * risk_reward_ratio
    return price + reward

