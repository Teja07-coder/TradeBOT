"""
Main Streamlit application - UI + Scheduler for swing trading assistant
"""
import sys
import os

# Add project root directory to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import streamlit as st
import pandas as pd
from pandas import Timestamp
import plotly.graph_objects as go
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import atexit
import threading
from datetime import datetime
from collections import Counter
import logging

from app.config import Config
from app.db import (
    init_db, save_signal, get_all_signals, get_signals_for_ticker,
    get_last_run_timestamp, save_run, clear_signals
)
from app.fetchers import get_ohlcv, get_fundamentals, get_news, scan_trending_today
from app.signals import generate_signal, get_signal_summary
from app.notifier import send_alert
from app.utils import setup_logging, normalize_watchlist
from app.indicators import compute_all_indicators
from app.patterns import detect_patterns

# Setup logging
logger = setup_logging()

# Initialize database
init_db()

# Initialize scheduler
scheduler = BackgroundScheduler(daemon=True)
scheduler.start()

# Page config
st.set_page_config(
    page_title="Swing Trading Assistant",
    page_icon="📈",
    layout="wide"
)

# Initialize session state
if 'watchlist' not in st.session_state:
    st.session_state.watchlist = Config.WATCHLIST

if 'scheduler_running' not in st.session_state:
    st.session_state.scheduler_running = False

def run_analysis(ticker: str) -> dict:
    """
    Run complete analysis for a ticker
    
    Returns dict with data and signal
    """
    try:
        logger.info(f"Running analysis for {ticker}")
        
        # Fetch data
        ohlcv_df = get_ohlcv(ticker)
        if ohlcv_df is None or ohlcv_df.empty:
            logger.warning(f"No data for {ticker}")
            return None
        
        fundamentals = get_fundamentals(ticker)
        news = get_news(ticker, days=2)
        
        # Generate signal
        signal = generate_signal(ticker, ohlcv_df, fundamentals, news)
        signal['fundamentals'] = fundamentals
        signal['news'] = news
        signal['ohlcv'] = ohlcv_df
        
        # Save to database
        save_signal(ticker, signal)
        save_run('success', ticker)
        
        # Send alert if needed
        if Config.ENABLE_ALERTS:
            send_alert(ticker, signal)
        
        logger.info(f"Analysis complete for {ticker}: {signal['action']}")
        return signal
        
    except Exception as e:
        logger.error(f"Error running analysis for {ticker}: {e}")
        save_run('error', ticker, str(e))
        return None

def run_all():
    """Run analysis for all tickers in watchlist"""
    watchlist = st.session_state.get('watchlist', Config.WATCHLIST)
    
    logger.info(f"Running analysis for {len(watchlist)} tickers")
    
    for ticker in watchlist:
        run_analysis(ticker)
    
    logger.info("Analysis complete for all tickers")

def trigger_run():
    """Trigger immediate run"""
    with st.spinner("Running analysis..."):
        run_all()
    st.rerun()

def plot_chart(df: pd.DataFrame, indicators: dict, signal: dict):
    """Plot candlestick chart with indicators"""
    fig = go.Figure()
    
    # Candlesticks
    fig.add_trace(go.Candlestick(
        x=df['Date'],
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='Price'
    ))
    
    # Add indicators
    if 'sma_20' in indicators and not indicators['sma_20'].empty:
        fig.add_trace(go.Scatter(
            x=df['Date'],
            y=indicators['sma_20'],
            name='SMA20',
            line=dict(color='orange', width=1)
        ))
    
    if 'sma_50' in indicators and not indicators['sma_50'].empty:
        fig.add_trace(go.Scatter(
            x=df['Date'],
            y=indicators['sma_50'],
            name='SMA50',
            line=dict(color='blue', width=1)
        ))
    
    # Add stop and target lines
    price = signal.get('price', 0)
    stop = signal.get('stop_price', 0)
    target = signal.get('target_price', 0)
    
    if stop > 0:
        fig.add_hline(y=stop, line_dash="dash", line_color="red", annotation_text="Stop Loss")
    if target > 0:
        fig.add_hline(y=target, line_dash="dash", line_color="green", annotation_text="Target")
    
    fig.update_layout(
        title='Price Chart with Indicators',
        yaxis_title='Price',
        xaxis_title='Date',
        hovermode='x unified',
        height=400
    )
    
    return fig

# Main UI
st.title("📈 Swing Trading Assistant")
st.markdown("Monitor your watchlist and get automated signals")

tab_dashboard, tab_trending, tab_patterns = st.tabs(["Dashboard", "Trending Today", "Candle Pattern AI"])

# Sidebar controls
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Watchlist input
    watchlist_input = st.text_area(
        "Watchlist (comma-separated)",
        value=','.join(st.session_state.watchlist),
        help="Enter ticker symbols separated by commas. E.g., TCS.NS,INFY.NS,RELIANCE.NS"
    )
    
    if st.button("Update Watchlist"):
        st.session_state.watchlist = normalize_watchlist(watchlist_input)
        st.success(f"Watchlist updated: {len(st.session_state.watchlist)} tickers")
        st.rerun()
    
    # Manual run button
    st.divider()
    if st.button("🚀 Run Now", type="primary"):
        trigger_run()

    # Clear DB button
    if st.button("🗑️ Clear DB"):
        clear_signals()
        st.success("Cleared saved signals. Run again to refresh with current watchlist.")
        st.rerun()
    
    # Scheduler interval
    st.divider()
    interval_min = st.number_input(
        "Schedule Interval (minutes)",
        min_value=1,
        max_value=10080,
        value=Config.SCHEDULER_INTERVAL_MINUTES,
        step=60
    )
    
    if st.button("Update Schedule"):
        # Remove existing jobs
        scheduler.remove_all_jobs()
        
        # Add new job
        scheduler.add_job(
            run_all,
            trigger=IntervalTrigger(minutes=interval_min),
            id='main_scheduler'
        )
        st.success(f"Scheduler set to run every {interval_min} minutes")
    
    # Alerts toggle
    st.divider()
    enable_alerts = st.checkbox(
        "Enable Telegram Alerts",
        value=Config.ENABLE_ALERTS
    )
    Config.ENABLE_ALERTS = enable_alerts
    
    # Database info
    st.divider()
    last_run = get_last_run_timestamp()
    if last_run:
        st.caption(f"Last run: {last_run}")
    else:
        st.caption("No runs yet")

# Add scheduled job on startup
if not scheduler.get_jobs():
    scheduler.add_job(
        run_all,
        trigger=IntervalTrigger(minutes=Config.SCHEDULER_INTERVAL_MINUTES),
        id='main_scheduler'
    )
    logger.info(f"Scheduler started with interval: {Config.SCHEDULER_INTERVAL_MINUTES} minutes")

# Main content area
col1, col2 = st.columns([2, 1])

with tab_dashboard:
    col1, col2 = st.columns([2, 1])
    with col1:
        st.header("📊 Current Signals")
        
        # Get latest signals and filter to current watchlist
        all_signals = [s for s in get_all_signals(limit=1000) if s['ticker'] in st.session_state.watchlist]
        
        if all_signals:
            # Group by ticker and get latest
            latest_by_ticker = {}
            for sig in all_signals:
                ticker = sig['ticker']
                if ticker not in latest_by_ticker:
                    latest_by_ticker[ticker] = sig
            
            # Convert to DataFrame
            signal_rows = []
            for ticker, sig in latest_by_ticker.items():
                signal_rows.append({
                    'Ticker': ticker,
                    'Action': sig['action'],
                    'Price': f"₹{sig['price']:.2f}",
                    'Score': sig['score'],
                    'Stop': f"₹{sig['stop_price']:.2f}",
                    'Target': f"₹{sig['target_price']:.2f}",
                    'Time': sig['timestamp']
                })
            
            df_signals = pd.DataFrame(signal_rows)
            
            # Display with color coding
            st.dataframe(df_signals, use_container_width=True, hide_index=True)
            
            # Ticker detail view
            st.divider()
            st.header("🔍 Ticker Detail")
            
            selected_ticker = st.selectbox(
                "Select ticker to view details",
                options=list(latest_by_ticker.keys())
            )
            
            if selected_ticker:
                sig = latest_by_ticker[selected_ticker]
                
                # Get full data
                signal_data = run_analysis(selected_ticker)
                
                if signal_data:
                    col_a, col_b, col_c = st.columns(3)
                    
                    with col_a:
                        st.metric("Signal", sig['action'])
                    with col_b:
                        st.metric("Price", f"₹{sig['price']:.2f}")
                    with col_c:
                        st.metric("Confidence", f"{abs(sig['score'])}%")
                    
                    # Chart
                    ohlcv = signal_data.get('ohlcv')
                    if ohlcv is not None and not ohlcv.empty:
                        indicators = compute_all_indicators(ohlcv)
                        fig = plot_chart(ohlcv, indicators, sig)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Reasons
                    st.subheader("📝 Reasons")
                    for reason in sig['reasons']:
                        st.write(f"- {reason}")
                    
                    # Fundamentals
                    st.subheader("💼 Fundamentals")
                    fundamentals = signal_data.get('fundamentals', {})
                    if fundamentals:
                        fund_df = pd.DataFrame([
                            ['Market Cap', f"₹{fundamentals.get('market_cap', 0):.0f} Cr"],
                            ['P/E Ratio', fundamentals.get('pe_ratio', 'N/A')],
                            ['Debt/Equity', fundamentals.get('debt_equity', 'N/A')],
                            ['ROE', fundamentals.get('roe', 'N/A')],
                            ['Sector', fundamentals.get('sector', 'N/A')],
                        ], columns=['Metric', 'Value'])
                        st.dataframe(fund_df, use_container_width=True, hide_index=True)
                    
                    # News
                    news = signal_data.get('news', [])
                    if news:
                        st.subheader("📰 Recent News")
                        for article in news[:5]:
                            st.markdown(f"[{article['title']}]({article['url']})")
                            st.caption(f"{article['source']} - {article['publishedAt']}")
        else:
            st.info("No signals yet. Click 'Run Now' to analyze your watchlist.")

    with col2:
        st.header("📈 Quick Stats")
        
        if all_signals:
            # Action counts
            actions = [s['action'] for s in all_signals]
            action_counts = Counter(actions)
            
            st.metric("Buy Signals", action_counts.get('BUY', 0))
            st.metric("Sell Signals", action_counts.get('SELL', 0))
            st.metric("Hold Signals", action_counts.get('HOLD', 0))
        
        st.divider()
        
        st.info("💡 **Tip**: Monitor signals regularly and always conduct your own research before trading.")
        
        # System info
        st.divider()
        st.caption("📡 Data sources: yfinance, NewsAPI")
        st.caption("🔔 Alerts: Telegram")
        st.caption("💾 Storage: SQLite")

with tab_trending:
    st.header("🔥 Trending Today")
    st.caption("Based on % change and volume spike vs 20-day avg.")
    if st.button("Scan Trending Now"):
        with st.spinner("Scanning NIFTY50 for trends..."):
            trending = scan_trending_today()
        if trending:
            st.dataframe(pd.DataFrame(trending), use_container_width=True, hide_index=True)
            # Optional: quick analyze first 5
            st.subheader("Quick Signals for Top Movers")
            for row in trending[:5]:
                t = row['ticker']
                data = run_analysis(t)
                if data:
                    st.write(f"{t}: {data['action']} (Score {data['score']}) at ₹{data['price']:.2f}")
        else:
            st.info("No strong movers detected per thresholds.")

with tab_patterns:
    st.header("🧠 Candle Pattern AI")
    t_ticker = st.text_input("Ticker for pattern analysis", value=(st.session_state.watchlist[0] if st.session_state.watchlist else "TCS.NS"))
    if st.button("Analyze Patterns"):
        with st.spinner("Fetching data and detecting patterns..."):
            df = get_ohlcv(t_ticker, period="6mo")
            if df is not None and not df.empty:
                pats = detect_patterns(df)
                if pats:
                    st.dataframe(pd.DataFrame(pats), use_container_width=True, hide_index=True)
                else:
                    st.info("No strong patterns detected in recent candles.")
            else:
                st.warning("No data available for this ticker.")

# Footer
st.divider()
with st.expander("📝 Logs (last 20 lines)"):
    try:
        with open('app.log', 'r') as f:
            lines = f.readlines()
            st.code(''.join(lines[-20:]))
    except:
        st.caption("No logs yet")

# Cleanup
def cleanup():
    """Cleanup scheduler on exit"""
    scheduler.shutdown()

atexit.register(cleanup)

