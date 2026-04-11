import streamlit as st
import pandas as pd
from dotenv import load_dotenv
import os
import time

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import List

# Load environment variables
load_dotenv(override=True)

# Configuration
OLLAMA_BASE_URL = "http://localhost:11434/v1"
MODEL_NAME = os.getenv('MODEL_NAME', 'gemma4:e4b')
BATCH_SIZE = int(os.getenv('BATCH_SIZE', 24))

CATEGORIES_LIST = [
    "Housing", "Transportation", "Food", "Healthcare",
    "Entertainment", "Shopping", "Education", "Travel",
    "Personal", "Insurance", "Investments", "Debt",
    "Gifts", "Income", "Interest", "Fees"
]

class TransactionCategory(BaseModel):
    id: str = Field(description="The exact numeric ID of the transaction")
    category: str = Field(description="The single category assigned, chosen strictly from the allowed list")

class BatchCategorization(BaseModel):
    results: List[TransactionCategory]


def classify_transactions_batch(transactions_dict):
    """
    Classify a batch of transactions using Instructor and Ollama API.
    transactions_dict: { row_index: "transaction description" }
    Returns: { row_index: "Category" }
    """
    transactions_text = ""
    for idx, desc in transactions_dict.items():
        transactions_text += f'ID: "{idx}" | Description: "{desc}"\n'

    prompt = f"""You are a precise financial transaction classifier.
    
    Categories List:
    {', '.join(CATEGORIES_LIST)}

    Rules:
    1. Categorize EACH transaction using EXACTLY one category from the list above.
    2. NEVER use the words "Expense", "Transfer", "Others", or "Other". Do not invent new categories!
    3. You must format your response as valid JSON matching the exact schema. See the example below.
    4. Use the Credit/Debit amounts (if provided) to help categorize: Debit indicates an expense/payment, while Credit indicates Income, refund, or a deposit.
    5. VERY IMPORTANT: For UPI transactions (e.g. "UPI/P2A/.../Name /Memo/..."), the "Memo" part (like "Taxi", "hair c", "Imarti") often explains the expense. Extract the intent from these memos.
    6. Rely on your knowledge of well-known company and brand names (e.g., "Zomato" -> Food, "Uber" -> Transportation, "Netflix" -> Entertainment) when they appear in the description.

    EXPECTED JSON OUTPUT FORMAT:
    {{
      "results": [
        {{
          "id": "1",
          "category": "Food"
        }},
        {{
          "id": "2",
          "category": "Income"
        }}
      ]
    }}
    
    Transactions to classify:
    {transactions_text}
    """

    try:
        client = instructor.from_openai(
            OpenAI(
                base_url=OLLAMA_BASE_URL,
                api_key="ollama" 
            ),
            mode=instructor.Mode.JSON
        )
        
        resp = client.chat.completions.create(
            model=MODEL_NAME,
            response_model=BatchCategorization,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_retries=3
        )
        
        parsed = { item.id: item.category for item in resp.results }
        return parsed
        
    except Exception as e:
        st.error(f"Instructor parsing failed: {str(e)}")
        return {}

def process_transactions(df, description_column, credit_column="None", debit_column="None"):
    """
    Process transactions in batches and update progress bar
    """
    total_rows = len(df)
    df['Category'] = ''
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i in range(0, total_rows, BATCH_SIZE):
        batch = df.iloc[i:min(i+BATCH_SIZE, total_rows)]
        
        # Prepare batch dict
        transactions_dict = {}
        for idx, row in batch.iterrows():
            desc = str(row[description_column])
            amounts = []
            if credit_column != "None" and pd.notna(row[credit_column]):
                try:
                    if float(row[credit_column]) > 0:
                        amounts.append(f"Credit: {row[credit_column]}")
                except (ValueError, TypeError):
                    amounts.append(f"Credit: {row[credit_column]}")
                    
            if debit_column != "None" and pd.notna(row[debit_column]):
                try:
                    if float(row[debit_column]) > 0:
                        amounts.append(f"Debit: {row[debit_column]}")
                except (ValueError, TypeError):
                    amounts.append(f"Debit: {row[debit_column]}")
            
            transactions_dict[str(idx)] = f"{desc} | {' | '.join(amounts)}" if amounts else desc
        
        status_text.text(f"Processing transactions {i} to {min(i+BATCH_SIZE, total_rows)} of {total_rows}...")
        
        # Call batch inference
        results = classify_transactions_batch(transactions_dict)
        
        # Update dataframe
        for idx in transactions_dict.keys():
            df.at[int(idx), 'Category'] = results.get(idx, "Error (Batch Failed)")
            
        progress = min(i + BATCH_SIZE, total_rows) / total_rows
        progress_bar.progress(progress)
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
        st.write("Select amount columns (optional, for charting):")
        col1, col2 = st.columns(2)
        with col1:
            credit_column = st.selectbox("Credit / Income Column", ["None"] + columns)
        with col2:
            debit_column = st.selectbox("Debit / Expense Column", ["None"] + columns)
        
        # Process button
        if st.button("Process Transactions"):
            with st.spinner('Processing transactions...'):
                processed_df = process_transactions(df, description_column, credit_column, debit_column)
                
                # Display results
                st.write("Preview of categorized transactions:")
                st.dataframe(processed_df.head())
                
                # Chart
                st.write("### Category Breakdown")
                plot_cols = []
                if credit_column != "None":
                    processed_df[credit_column] = pd.to_numeric(processed_df[credit_column], errors='coerce').fillna(0)
                    plot_cols.append(credit_column)
                if debit_column != "None":
                    processed_df[debit_column] = pd.to_numeric(processed_df[debit_column], errors='coerce').fillna(0)
                    if debit_column not in plot_cols:
                        plot_cols.append(debit_column)
                
                if plot_cols:
                    # Group by category for selected columns
                    summary_df = processed_df.groupby('Category')[plot_cols].sum()
                    st.bar_chart(summary_df)
                else:
                    st.bar_chart(processed_df['Category'].value_counts())
                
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
