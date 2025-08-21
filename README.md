# Transaction Categorizer

A vibe-coded application to automatically categorize your bank transactions using a local LLM (Ollama). Combine it with Excel/any other data analysis tool for budgeting. Simple user interface, no feature clutter.

## Prerequisites

1. Python 3.7 or higher
2. Ollama server running locally
3. Required Python packages (install using `pip install -r requirements.txt`)

## Setup

1. Clone this repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Make sure Ollama is running locally
4. Configure the `.env` file with your settings:
   ```
   OLLAMA_API_URL=http://localhost:11434/api/generate
   MODEL_NAME=mistral
   BATCH_SIZE=50
   ```

## Running the Application

1. Start the application:
   ```
   streamlit run app.py
   ```
2. Open your web browser and go to `http://localhost:8501`
3. Upload a CSV file containing your bank transactions
4. Select the transaction description column
5. Click "Process Transactions"
6. Download the categorized transactions when complete

## Features

- CSV file upload
- Automatic transaction categorization using AI
- Progress tracking
- Batch processing to prevent server overload
- Downloadable results
- User-friendly interface
