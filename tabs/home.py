import streamlit as st

def show():
    # Page Title
    st.markdown("<p class='big-font'>🚀 Welcome to FiscalMind</p>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Your Smart AI-driven Stock Market and Financial News Analysis Platform</p>", unsafe_allow_html=True)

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

    st.markdown("---")

    # Features Section
    st.markdown("<p class='big-font'>🔍 Key Features:</p>", unsafe_allow_html=True)

    features = [
        "📈 <b>InfoHub</b> - Track stock performance, price trends, and financial insights.",
        "🕯️ <b>Candlestick Charts</b> - Visualize price movements with interactive charts.",
        "📰 <b>News QnA</b> - Extract key insights from financial news articles.",
        "🔮 <b>Prediction Zone</b> - AI-powered stock price forecasting (1-30 days).",
        "📉 <b>Technical Indicators</b> - Analyze trends with SMA and EMA moving averages."
    ]

    for feature in features:
        st.markdown(f"<p class='feature-text'>{feature}</p>", unsafe_allow_html=True)

    st.markdown("---")

    # Call to Action
    st.markdown("<p class='sub-header'>Get started with stock analysis! Dive into <b>InfoHub</b> or explore predictions in the <b>Prediction Zone</b>.</p>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Explore InfoHub"):
            st.session_state["page"] = "stock_info_dashboard"
            st.rerun()
    with col2:
        if st.button("Visit Prediction Zone"):
            st.session_state["page"] = "stock_prediction_dashboard"
            st.rerun()
