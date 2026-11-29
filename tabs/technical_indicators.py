import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import ta


def show():
    # Custom Styling
    st.markdown("""
        <style>
            /* Main page styling */
            .appview-container { 
                background-color: #0e1117 !important; 
                color: white !important;
            }
            .big-font { font-size: 36px !important; font-weight: bold; }
            .sub-header { font-size: 20px; color: #c0c0c0; }
            .feature-text { font-size: 18px; }
            .highlight { color: #f39c12; font-weight: bold; }
            .stButton>button {
                border-radius: 8px;
                background-color: #f39c12;
                color: black;
                font-size: 18px;
                font-weight: bold;
                padding: 10px;
            }
        </style>
    """, unsafe_allow_html=True)

    # App Title
    st.markdown("<p class='big-font'>📈 Stock Technical Analysis Dashboard</p>", unsafe_allow_html=True)


    # Sidebar for Stock Selection and Date Range
    st.sidebar.markdown("<p class='sub-header'>Stock Selection</p>", unsafe_allow_html=True)
    ticker = st.sidebar.text_input("Enter Stock Ticker")
    start_date = st.sidebar.date_input("Start Date")
    end_date = st.sidebar.date_input("End Date")
    
    if not ticker:
        st.warning("Please enter a stock ticker symbol to fetch the data.")
    else:
        data = yf.download(ticker, start_date, end_date)
        if data.empty:
            st.warning("No data available for the given ticker and/or date range. Please check your inputs.")
            return
        
        data = data[['Open', 'High', 'Low', 'Close']].dropna()
        close_series = data['Close'].squeeze()

        # Calculate Technical Indicators
        data['SMA_50'] = ta.trend.sma_indicator(close_series, window=50)
        data['SMA_200'] = ta.trend.sma_indicator(close_series, window=200)
        data['EMA_50'] = ta.trend.ema_indicator(close_series, window=50)
        data['EMA_200'] = ta.trend.ema_indicator(close_series, window=200)
        data['RSI'] = ta.momentum.rsi(close_series, window=14)

        macd = ta.trend.MACD(close_series)
        data['MACD'] = macd.macd()
        data['Signal'] = macd.macd_signal()

        bollinger = ta.volatility.BollingerBands(close_series, window=20)
        data['BB_High'] = bollinger.bollinger_hband()
        data['BB_Low'] = bollinger.bollinger_lband()

        data.dropna(inplace=True)

        # Candlestick Chart
        st.markdown("<p class='sub-header'>Stock Price with Moving Averages and EMA</p>", unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=data.index, y=data['SMA_50'], mode='lines', name='SMA 50', line=dict(color='blue')))
        fig.add_trace(go.Scatter(x=data.index, y=data['SMA_200'], mode='lines', name='SMA 200', line=dict(color='red')))
        fig.add_trace(go.Scatter(x=data.index, y=data['EMA_50'], mode='lines', name='EMA 50', line=dict(color='purple', dash='dot')))
        fig.add_trace(go.Scatter(x=data.index, y=data['EMA_200'], mode='lines', name='EMA 200', line=dict(color='orange', dash='dot')))
        fig.update_layout(xaxis_title='Date', yaxis_title='Price', xaxis_rangeslider_visible=False)
        st.plotly_chart(fig)

        # RSI Indicator
        st.markdown("<p class='sub-header'>Relative Strength Index (RSI)</p>", unsafe_allow_html=True)
        fig_rsi = go.Figure()
        fig_rsi.add_trace(go.Scatter(x=data.index, y=data['RSI'], mode='lines', name='RSI', line=dict(color='purple')))
        fig_rsi.add_hline(y=70, line_dash="dot", line_color='red', annotation_text="Overbought")
        fig_rsi.add_hline(y=30, line_dash="dot", line_color='green', annotation_text="Oversold")
        st.plotly_chart(fig_rsi)

        # MACD Indicator
        st.markdown("<p class='sub-header'>MACD (Moving Average Convergence Divergence)</p>", unsafe_allow_html=True)
        fig_macd = go.Figure()
        fig_macd.add_trace(go.Scatter(x=data.index, y=data['MACD'], mode='lines', name='MACD', line=dict(color='blue')))
        fig_macd.add_trace(go.Scatter(x=data.index, y=data['Signal'], mode='lines', name='Signal Line', line=dict(color='orange')))
        st.plotly_chart(fig_macd)

        # Bollinger Bands
        st.markdown("<p class='sub-header'>Bollinger Bands</p>", unsafe_allow_html=True)
        fig_bb = go.Figure()
        fig_bb.add_trace(go.Scatter(x=data.index, y=data['BB_High'], mode='lines', name='Upper Band', line=dict(color='red')))
        fig_bb.add_trace(go.Scatter(x=data.index, y=data['Close'].to_numpy().flatten(), mode='lines', name='Close Price', line=dict(color='blue')))
        fig_bb.add_trace(go.Scatter(x=data.index, y=data['BB_Low'], mode='lines', name='Lower Band', line=dict(color='green')))
        st.plotly_chart(fig_bb)

        # Show raw data
        st.markdown("<p class='sub-header'>Stock Data</p>", unsafe_allow_html=True)
        st.write(data.tail())
