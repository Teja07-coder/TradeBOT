"""
Tests for technical indicators
"""
import pandas as pd
import numpy as np
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.indicators import sma, rsi, atr

def test_sma():
    """Test Simple Moving Average calculation"""
    # Create sample data
    dates = pd.date_range('2024-01-01', periods=50, freq='D')
    prices = 100 + np.cumsum(np.random.randn(50))
    
    df = pd.DataFrame({
        'Date': dates,
        'Close': prices,
        'High': prices * 1.02,
        'Low': prices * 0.98,
        'Open': prices,
        'Volume': np.random.randint(1000, 10000, 50)
    })
    
    # Calculate SMA20
    sma_20 = sma(df, 20, 'Close')
    
    assert len(sma_20) == len(df), "SMA length should match DataFrame length"
    assert not sma_20.isna().all(), "SMA should have valid values"
    
    # Check that last value is approximately recent average
    last_price = df['Close'].iloc[-1]
    recent_avg = df['Close'].tail(20).mean()
    assert abs(sma_20.iloc[-1] - recent_avg) < 0.01, "SMA should be close to recent average"
    
    print("✓ SMA test passed")

def test_rsi():
    """Test RSI calculation"""
    # Create trending data
    dates = pd.date_range('2024-01-01', periods=30, freq='D')
    prices = 100 + np.cumsum(np.ones(30))  # Uptrend
    
    df = pd.DataFrame({
        'Date': dates,
        'Close': prices,
        'High': prices * 1.02,
        'Low': prices * 0.98,
        'Open': prices,
        'Volume': np.random.randint(1000, 10000, 30)
    })
    
    rsi_14 = rsi(df, 14, 'Close')
    
    assert len(rsi_14) == len(df), "RSI length should match DataFrame length"
    assert not rsi_14.isna().all(), "RSI should have valid values"
    
    # RSI should be between 0 and 100
    valid_rsis = rsi_14.dropna()
    assert all((valid_rsis >= 0) & (valid_rsis <= 100)), "RSI should be between 0 and 100"
    
    print("✓ RSI test passed")

def test_atr():
    """Test ATR calculation"""
    dates = pd.date_range('2024-01-01', periods=30, freq='D')
    base_prices = 100 + np.random.randn(30)
    
    df = pd.DataFrame({
        'Date': dates,
        'Close': base_prices,
        'High': base_prices + np.abs(np.random.randn(30)),
        'Low': base_prices - np.abs(np.random.randn(30)),
        'Open': base_prices,
        'Volume': np.random.randint(1000, 10000, 30)
    })
    
    atr_14 = atr(df, 14)
    
    assert len(atr_14) == len(df), "ATR length should match DataFrame length"
    assert not atr_14.isna().all(), "ATR should have valid values"
    
    # ATR should be positive
    valid_atrs = atr_14.dropna()
    assert all(valid_atrs > 0), "ATR should be positive"
    
    print("✓ ATR test passed")

if __name__ == '__main__':
    print("Running indicator tests...\n")
    test_sma()
    test_rsi()
    test_atr()
    print("\nAll tests passed! ✓")

