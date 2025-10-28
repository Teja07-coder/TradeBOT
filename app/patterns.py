"""
Candlestick pattern detection utilities
"""
from typing import List, Dict
import pandas as pd

def _body(o: float, c: float) -> float:
    return abs(c - o)

def _range(h: float, l: float) -> float:
    return h - l

def detect_patterns(df: pd.DataFrame) -> List[Dict]:
    """
    Detect a few common candle patterns on the latest bar(s).
    Returns list of {name, signal, confidence, reason}
    """
    patterns: List[Dict] = []
    if df is None or df.empty or len(df) < 3:
        return patterns

    d = df.reset_index(drop=True)
    o1, h1, l1, c1 = float(d.iloc[-3]['Open']), float(d.iloc[-3]['High']), float(d.iloc[-3]['Low']), float(d.iloc[-3]['Close'])
    o2, h2, l2, c2 = float(d.iloc[-2]['Open']), float(d.iloc[-2]['High']), float(d.iloc[-2]['Low']), float(d.iloc[-2]['Close'])
    o3, h3, l3, c3 = float(d.iloc[-1]['Open']), float(d.iloc[-1]['High']), float(d.iloc[-1]['Low']), float(d.iloc[-1]['Close'])

    body3 = _body(o3, c3)
    rng3 = _range(h3, l3)
    body_ratio3 = body3 / rng3 if rng3 else 0

    # 1) Bullish engulfing: day2 red, day3 green and body engulfs day2 body
    if c2 < o2 and c3 > o3 and (min(o3, c3) <= min(o2, c2)) and (max(o3, c3) >= max(o2, c2)):
        patterns.append({
            'name': 'Bullish Engulfing',
            'signal': 'BULLISH',
            'confidence': 70,
            'reason': 'Green candle engulfed prior red body'
        })

    # 2) Bearish engulfing: day2 green, day3 red and body engulfs day2 body
    if c2 > o2 and c3 < o3 and (min(o3, c3) <= min(o2, c2)) and (max(o3, c3) >= max(o2, c2)):
        patterns.append({
            'name': 'Bearish Engulfing',
            'signal': 'BEARISH',
            'confidence': 70,
            'reason': 'Red candle engulfed prior green body'
        })

    # 3) Hammer: small body near top, long lower shadow
    lower_shadow = min(o3, c3) - l3
    upper_shadow = h3 - max(o3, c3)
    if body_ratio3 < 0.3 and lower_shadow > body3 * 2 and upper_shadow < body3:
        patterns.append({
            'name': 'Hammer',
            'signal': 'BULLISH',
            'confidence': 60,
            'reason': 'Long lower shadow with small real body'
        })

    # 4) Shooting Star: small body near bottom, long upper shadow
    if body_ratio3 < 0.3 and upper_shadow > body3 * 2 and lower_shadow < body3:
        patterns.append({
            'name': 'Shooting Star',
            'signal': 'BEARISH',
            'confidence': 60,
            'reason': 'Long upper shadow with small real body'
        })

    return patterns


