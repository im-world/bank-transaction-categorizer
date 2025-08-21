import streamlit as st
import pandas as pd
import requests
import json
from dotenv import load_dotenv
import os
import time

# Load environment variables
load_dotenv()

# Configuration
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL')
MODEL_NAME = os.getenv('MODEL_NAME')
BATCH_SIZE = int(os.getenv('BATCH_SIZE', 50))

def classify_transaction(description):
    """
    Classify a single transaction using Ollama API
    """
    prompt = f"""You are a financial transaction classifier. Based on the following transaction description,
    classify it into one of these categories:
    - Housing (Rent, Mortgage, Utilities, Maintenance)
    - Transportation (Car payments, Gas, Public transit, Car maintenance)
    - Food (Groceries, Restaurants, Take-out)
    - Healthcare (Medical bills, Medications, Insurance)
    - Entertainment (Movies, Games, Streaming services, Hobbies)
    - Shopping (Clothing, Electronics, Home goods)
    - Education (Tuition, Books, Courses)
    - Travel (Flights, Hotels, Vacation expenses)
    - Personal Care (Haircuts, Gym, Beauty products)
    - Insurance (Life, Property, Vehicle)
    - Savings & Investments
    - Debt Payments (Credit card, Loans)
    - Gifts & Donations
    - Other

    Transaction description: {description}
    
    Return only the category name, nothing else."""

    try:
        response = requests.post(
            OLLAMA_API_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            }
        )
        if response.status_code == 200:
            return response.json()['response'].strip()
        else:
            return "Other"
    except Exception as e:
        st.error(f"Error in classification: {str(e)}")
        return "Other"

def process_transactions(df, description_column):
    """
    Process transactions in batches and update progress bar
    """
    total_rows = len(df)
    df['Category'] = ''
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i in range(0, total_rows, BATCH_SIZE):
        batch = df.iloc[i:min(i+BATCH_SIZE, total_rows)]
        for idx, row in batch.iterrows():
            df.at[idx, 'Category'] = classify_transaction(str(row[description_column]))
            progress = (i + len(batch)) / total_rows
            progress_bar.progress(progress)
            status_text.text(f"Processing transactions... {int(progress * 100)}% complete")
            time.sleep(0.1)  # Small delay to prevent overwhelming the server
    
    status_text.text("Processing complete!")
    return df

def main():
    st.title("Transaction Categorizer")
    st.write("Upload your transaction data and let AI categorize it for you!")

    # File upload
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
    
    if uploaded_file is not None:
        # Load the CSV file
        df = pd.read_csv(uploaded_file)
        
        # Show available columns
        st.write("Available columns in your CSV:")
        columns = df.columns.tolist()
        description_column = st.selectbox("Select the description column", columns)
        
        # Process button
        if st.button("Process Transactions"):
            with st.spinner('Processing transactions...'):
                processed_df = process_transactions(df, description_column)
                
                # Display results
                st.write("Preview of categorized transactions:")
                st.dataframe(processed_df.head())
                
                # Download button
                csv = processed_df.to_csv(index=False)
                st.download_button(
                    label="Download categorized transactions",
                    data=csv,
                    file_name="categorized_transactions.csv",
                    mime="text/csv"
                )

if __name__ == "__main__":
    main()
