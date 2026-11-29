import numpy as np
import pandas as pd
import yfinance as yf
import streamlit as st
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from keras.layers import Dense, Dropout, GRU 
from keras.models import Sequential , load_model

def fetch_stock_data(ticker, start_date, end_date):

    try:
        # Fetch data using yfinance
        data = yf.download(ticker, start=start_date, end=end_date)
        return data

    except Exception as e:
        st.error(f"Error fetching stock data: {e}")
        return None

def plot_closing_graph(data):

    # Plot the 'Closing price' line graph
    st.subheader('Closing Price vs Time Chart')
    fig = plt.figure(figsize=(12,6))
    plt.plot(data.Close)
    st.pyplot(fig)

def plot_moving_averages(data):
    
    # Calculate moving averages : choose among the 2 options namely SMA, EMA
    st.subheader("Choose type of Moving Average Analytics")
    options=["Select an option","Simple Moving Average - SMA","EMA - Exponential Moving Average"]
    selected_option = st.selectbox("Choose an option :", options)

    if selected_option == "Simple Moving Average - SMA":
        st.subheader('Closing Price vs Time Chart 100SMA & 200SMA')
        fig = plt.figure(figsize=(12,6))
        ma100 = data.Close.rolling(window=100,min_periods=1).mean()
        ma200 = data.Close.rolling(window=200,min_periods=1).mean()
        plt.plot(data.Close)
        plt.plot(ma100, 'r', label="sma100")
        plt.plot(ma200, 'g', label="sma200")
        plt.legend()
        st.pyplot(fig)

    elif selected_option=="EMA - Exponential Moving Average": 
        st.subheader('Closing Price vs Time Chart 100 EMA & 200 EMA')
        ema100 = data.Close.ewm(span=100, adjust=False).mean()
        ema200 = data.Close.ewm(span=200, adjust=False).mean()
        fig = plt.figure(figsize=(12,6))
        plt.plot(data.Close)
        plt.plot(ema100, 'r', label="ema100")
        plt.plot(ema200, 'g', label="ema200")
        plt.legend()
        st.pyplot(fig)

def prepare_train_data(ticker, data, past_days):

    # Segregating into Training and Testing Dataset
    data_training = pd.DataFrame(data[str(ticker)][:int(len(data)*0.70)])
    data_testing = pd.DataFrame(data[str(ticker)][int(len(data)*0.70):])            
    
    # Applying some Scaling function
    scaler = StandardScaler()
    data_training_array = scaler.fit_transform(data_training)
    
    # Further divide training dataset to develop a time series forecasting dataset
    X_train = []
    Y_train = []

    for i in range(past_days,len(data_training_array)):
        X_train.append(data_training_array[i-past_days: i])
        Y_train.append(data_training_array[i, 0])
    
    X_train , Y_train = np.array(X_train),np.array(Y_train) 
    return data_training, data_testing, X_train , Y_train , scaler

def build_model(X_train, Y_train, epochs):
    # build model 
    model = Sequential()

    model.add(GRU(units=50, activation='tanh', return_sequences = True, input_shape = (X_train.shape[1],1))) 
    model.add(Dropout(0.2))

    model.add(GRU(units=60, activation='tanh', return_sequences = True)) 
    model.add(Dropout(0.3))

    model.add(GRU(units=80, activation='tanh', return_sequences = True)) 
    model.add(Dropout(0.4))

    model.add(GRU(units=120, activation='tanh')) 
    model.add(Dropout(0.5))

    model.add(Dense(units = 1))

    model.compile(optimizer='adam', loss='mean_squared_error')
    model.fit(X_train, Y_train, epochs=epochs)

    # save the model
    model.save("keras_model.keras")
    
    # load the model
    model = load_model('keras_model.keras')
    return model

def prepare_test_data(data_training, data_testing, past_days, scaler):
    
    # setting up the test dataset
    past_100_days = data_training.tail(100)
    final_data = pd.concat([past_100_days, data_testing], ignore_index=True)
    input_data = scaler.transform(final_data)

    X_test = []
    Y_test = []

    for i in range(past_days, input_data.shape[0]):
        X_test.append(input_data[i-past_days:i])
        Y_test.append(input_data[i, 0])

    X_test , Y_test = np.array(X_test), np.array(Y_test)
    return X_test, Y_test

def make_predictions(model, X_test, Y_test, prediction_days, scaler):
    
    # Making Predictions 
    Y_predicted = model.predict(X_test)
    
    # Predict Future Days
    future_predictions = []
    last_window = X_test[-1]

    for _ in range(prediction_days):
        prediction = model.predict(np.array([last_window]))
        future_predictions.append(prediction[0, 0])
        last_window = np.concatenate((last_window[1:], prediction), axis=0)

    # Inverse Transform Predictions
    Y_predicted = scaler.inverse_transform(Y_predicted)
    Y_test = scaler.inverse_transform(Y_test.reshape(-1, 1))
    future_predictions = scaler.inverse_transform(np.array(future_predictions).reshape(-1, 1))
    return Y_test, Y_predicted, future_predictions

def actual_future_price(ticker, end_date):
    start_date = pd.to_datetime(end_date)
    end_date = start_date+pd.Timedelta(days=10)

    future_data = yf.download(ticker,start_date, end_date)
    future_data.reset_index(inplace=True)
    future_data = future_data.Close
    return future_data

def plot_predictions(Y_test, Y_predicted, future_predictions, future_data):

    # final prediction line graphs
    fig = plt.figure(figsize=(12,6))
    plt.plot(Y_test,'b', label="Original Price")
    plt.plot(Y_predicted,'r', label="Predicted Price")
    
    # Calculate Starting Day Count for Future Predictions
    start_day_count = len(Y_test)

    # Create Day Count Range for Future Predictions, starting after the test data
    future_days_range_1 = range(start_day_count, start_day_count + len(future_predictions))
    future_days_range_2 = range(start_day_count, start_day_count + len(future_data))

    # Plot Future Predictions with Corrected Day Count
    plt.plot(future_days_range_1, future_predictions, 'g', label="Future Predictions")
    plt.plot(future_days_range_2, future_data, 'maroon', label="Actual Future Price")

    plt.xlabel("Days")  # Updated label
    plt.ylabel("Price")
    plt.legend()
    st.pyplot(fig)

def display_prediction_results(Y_test, Y_predicted):

    # display dataframe containing both the actual and predicted values
    comp_data = {
        'Actual Price Points': Y_test.flatten(),
        'Predicted Price Points': Y_predicted.flatten()
    }
    comp_data = pd.DataFrame(comp_data)
    st.write("View Results:")
    st.dataframe(comp_data)

def display_evaluation_metrics(model, X_test, Y_test): 

    # checking ultimate 'loss' and 'mae' metrics
    loss = model.evaluate(X_test, Y_test)
    st.write(f"Mean Squared Error (MSE): {round(loss,5)}")

def show():

    # Custom Styling for Streamlit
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

    # Title
    st.markdown("<p class='big-font'>🚀 Welcome to Stock Prediction</p>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>AI-driven Stock Price Forecasting Platform</p>", unsafe_allow_html=True)

    st.markdown("---")

    # Sidebar Inputs
    ticker = st.sidebar.text_input("Enter Stock Ticker:").upper()
    start_date = st.sidebar.date_input("Start Date: ")
    end_date = st.sidebar.date_input("End Date: ")
    prediction_days = st.sidebar.slider("Prediction Horizon (Days):", 1, 30, 10)  # Prediction Horizon
    past_days = st.sidebar.slider("Past Days for Prediction:", 50, 200, 50) # Past days parameter
    epochs = st.sidebar.slider("Training Epochs:", 30, 100, 50) # Epochs parameter


    if not ticker:
        st.warning("Please enter a stock ticker symbol to fetch the data.")
    else:
        
        data = fetch_stock_data(ticker,start_date,end_date)
        if data.empty:
            st.warning("No data available for the given ticker and/or date range. Please check your inputs.")
        
        else:
            # Remove null values
            data = data[['Close']].dropna()

            # Plot the 'Closing price' line graph
            plot_closing_graph(data)
            
            # Calculate moving averages : choose among the 2 options namely SMA, EMA
            plot_moving_averages(data)

            data = data.Close

            # Splitting Data into Training and Testing Datasets
            st.subheader("Predictions vs Original")

            # Add a button to initiate the Stock Prediction process
            if st.sidebar.button("Process"): # Process only if the button is clicked
                
                # Segregating into Training and Testing Dataset
                data_training,data_testing, X_train, Y_train, scaler = prepare_train_data(ticker, data, past_days)
                
                # build model 
                model = build_model(X_train, Y_train, epochs)

                # setting up the test dataset
                X_test , Y_test = prepare_test_data(data_training, data_testing,past_days, scaler)
                
                # actual future price values given prediction duration
                future_data = actual_future_price(ticker, end_date)

                # Making Predictions 
                Y_test, Y_predicted, future_predictions = make_predictions(model, X_test, Y_test, prediction_days, scaler)
                
                # Plot final Predictions
                plot_predictions(Y_test,Y_predicted,future_predictions, future_data)
                
                # Display comparison results
                display_prediction_results(Y_test, Y_predicted)
                
                # Display metrics
                display_evaluation_metrics(model,X_test,Y_test)
