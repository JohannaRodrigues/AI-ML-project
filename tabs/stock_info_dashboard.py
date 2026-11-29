import streamlit as st
import numpy as np
import yfinance as yf
import plotly.express as px
from alpha_vantage.fundamentaldata import FundamentalData
from stocknews import StockNews
from dotenv import load_dotenv
import os
import pandas as pd
import plotly.graph_objects as go

def show():
    # Page Title
    st.markdown("<p class='big-font'>🚀 Welcome to InfoHub</p>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Track stock performance, analyze financial insights, and get AI-powered predictions</p>", unsafe_allow_html=True)

    # Custom Styling
    st.markdown("""
        <style>
            .big-font { font-size: 36px !important; font-weight: bold; }
            .sub-header { font-size: 20px; color: #c0c0c0; }
            .stButton>button {
                border-radius: 8px;
                background-color: #f39c12;
                color: black;
                font-size: 18px;
                font-weight: bold;
                padding: 10px;
            }
            .news-card {
                background-color: #2e2e2e;
                padding: 15px;
                border-radius: 10px;
                margin-bottom: 10px;
                box-shadow: 2px 2px 10px rgba(255, 255, 255, 0.1);
            }
            .news-title { font-size: 18px; font-weight: bold; color: #f39c12; }
            .news-summary { font-size: 16px; color: #c0c0c0; }
            .news-meta { font-size: 14px; color: #aaaaaa; }
        </style>
    """, unsafe_allow_html=True)

    # Title
    st.title('📈 Stock Dashboard')

    # Sidebar Inputs
    ticker = st.sidebar.text_input('Enter Stock Ticker:')
    start_date = st.sidebar.date_input('Start Date')
    end_date = st.sidebar.date_input('End Date')

    if not ticker:
        st.warning("Please enter a stock ticker symbol to fetch the data.")
        return

    try:
        latest_price = yf.Ticker(ticker).history(period="1d", interval="1m")['Close'].iloc[-1]
        st.subheader(f'📍 **{ticker.upper()} Latest Price** : ${latest_price:.2f}')
    except Exception as e:
        st.error(f"Error fetching live price: {e}")
        return

    try:
        data = yf.download(ticker, start=start_date, end=end_date)
        if data.empty:
            st.warning("No data available for the given ticker and/or date range.")
        else:
            fig = px.line(data, x=data.index, y=data['Close'].to_numpy().flatten(), title=f'{ticker.upper()} Stock Price')
            st.plotly_chart(fig)

            # Select relevant columns & remove NaNs
            data = data[['Open', 'High', 'Low', 'Close']].dropna()
            
            new_data = {
                'Date': data.index.strftime('%Y-%m-%d').to_numpy(),
                'Open': data['Open'].to_numpy().flatten(),
                'High': data['High'].to_numpy().flatten(),
                'Low': data['Low'].to_numpy().flatten(),
                'Close': data['Close'].to_numpy().flatten()
            }
            df = pd.DataFrame(new_data)
            
            # Create the candlestick chart
            fig = go.Figure(data=[go.Candlestick(
                x=df['Date'],
                open=df['Open'],
                high=df['High'],
                low=df['Low'],
                close=df['Close']
            )])
            
            fig.update_layout(
                title=f'<span class="highlight">{ticker.upper()}</span> Candlestick Chart',
                xaxis_title='Date',
                yaxis_title='Price',
                template="plotly_dark"
            )
            
            st.plotly_chart(fig)

    except Exception as e:
        st.error(f"Error fetching stock data: {e}")
        return

    # Tabs for Sections
    pricing_data, fundamental_data, news = st.tabs(["Pricing Data", "Fundamental Data", "Top 10 News"])

    with pricing_data:
        st.header('📊 Price Movements')
        if not data.empty:
            data['% Change'] = data['Close'].pct_change() * 100
            data.dropna(inplace=True)
            st.write(data)
            
            annual_return = data['% Change'].mean() * 252
            stdev = data['% Change'].std() * np.sqrt(252)
            risk_adj_return = annual_return / stdev if stdev != 0 else np.nan
            
            st.write(f'📈 **Annual Return:** {annual_return:.2f} %')
            st.write(f'📉 **Standard Deviation:** {stdev:.2f} %')
            st.write(f'⚖ **Risk-Adjusted Return:** {risk_adj_return:.2f}')

    with fundamental_data:
        load_dotenv()
        st.header('📑 Fundamental Data')
        key = os.getenv('ALPHA_VANTAGE_API_KEY')
        fd = FundamentalData(key, output_format='pandas')
        
        try:
            st.subheader('📌 Balance Sheet')
            bs = fd.get_balance_sheet_annual(ticker)[0].T[2:]
            st.write(bs)
            
            st.subheader('📌 Income Statement')
            is1 = fd.get_income_statement_annual(ticker)[0].T[2:]
            st.write(is1)
            
            st.subheader('📌 Cash Flow Statement')
            cf = fd.get_cash_flow_annual(ticker)[0].T[2:]
            st.write(cf)
        except Exception as e:
            st.error(f"Error fetching fundamental data: {e}")

    with news:
        st.header(f'📰 Latest News on {ticker.upper()}')
        try:
            sn = StockNews(ticker, save_news=False)
            df_news = sn.read_rss()
            if df_news.empty:
                st.warning("No news available for this ticker.")
            else:
                for i in range(min(10, len(df_news))):
                    st.markdown(f"""
                        <div class="news-card">
                            <p class="news-title">📰 {df_news['title'][i]}</p>
                            <p class="news-meta">📅 Published: {df_news['published'][i]}</p>
                            <p class="news-summary">📃 {df_news['summary'][i]}</p>
                            <p class="news-meta">📊 Title Sentiment: {df_news['sentiment_title'][i]:.2f} | News Sentiment: {df_news['sentiment_summary'][i]:.2f}</p>
                        </div>
                    """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error fetching news: {e}")
