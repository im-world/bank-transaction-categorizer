<div align="center">
  <h1>Transaction Categorizer</h1>
  <p><b>100% Local · Private · Auto-Budget Analyser</b></p>
</div>

**Transaction Categorizer** is a vibe-coded, completely offline web application that automatically categorizes your bank transactions using a local Large Language Model (Ollama). It is designed to be fully private, meaning your financial data never leaves your computer, and seamlessly integrates with Excel or any other data analysis tool for your budgeting needs.

![Auto-Budget Analyser Demo](auto_budget_demo.gif)
*(Note: The categorization process in this demo has been sped up for brevity)*

## ✨ Features

- **100% Private & Offline:** Your bank transaction text never leaves your machine. Processing runs purely locally.
- **Smart AI Categorization:** Extracts rich context directly from transaction descriptions and UPI memos (e.g. naturally resolving "Zomato" to Food, "Uber" to Transportation).
- **Dual Amount Columns:** Supports distinct Credit/Income and Debit/Expense columns to inherently improve categorization accuracy and render comparative charts.
- **Vibe-coded UI:** A simple, feature-clutter-free, user-friendly interface built with Streamlit.
- **Batch Processing Engine:** Intelligently processes transactions in batches to prevent server overload while streaming progress automatically.
- **Instant Export:** Instantly download the deeply categorized transactions back as a CSV for easy pivot-table charting in Excel.

---

## 🚀 Setup & Installation

### 1. Install & Run Ollama
This application uses Ollama to run the Large Language Model locally for zero-cost and complete privacy.

1. Download and install Ollama from [ollama.com](https://ollama.com/).
2. Open your terminal or command prompt.
3. Pull the required model (by default, the app uses `gemma4:e4b`, but you can use others). Run this command:
   ```bash
   ollama pull gemma4:e4b
   ```
4. Start the Ollama server:
   ```bash
   ollama serve
   ```
   *(Note: On Windows and macOS, the Ollama app usually runs in the background automatically after installation.)*

### 2. Python Environment Setup
1. Ensure you have **Python 3.7 or higher** installed.
2. Clone this repository to your local machine.
3. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # On Windows:
   .\.venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Configuration
If you wish to change defaults, create a `.env` file in the root directory. The default settings are:
```env
OLLAMA_BASE_URL=http://localhost:11434/v1
MODEL_NAME=gemma4:e4b
BATCH_SIZE=24
```

---

## 📖 How to Use

1. **Start the App:** Open your terminal and run:
   ```bash
   streamlit run app.py
   ```
2. **Access UI:** Open your web browser and navigate to `http://localhost:8501`.
3. **Upload Data:** Upload a CSV file containing your bank transactions.
4. **Map Columns:** 
   - Select your transaction description column. 
   - (Optional) Select your Credit / Income and Debit / Expense columns to enable visual category breakdown charts!
5. **Process:** Click **"Process Transactions"**. You will see a live progress bar.
6. **Download:** Review the spending visual charts, preview the data, and click **"Download categorized transactions"** to save your structured `.csv`!

---

## 🤝 Support the Developer

**Transaction Categorizer** is completely free, open-source, and has no hidden tracking. If this tool saved you hours of manual budgeting, please consider supporting its ongoing development!

---

## 🛠️ Contributing

Contributions are welcome! Please ensure that any proposed changes adhere to the project's coding standards and our core objective of maintaining an accessible, private auto-budget analyser with a minimal UI. Note: For any pull requests utilizing AI-generated code, a human-in-the-loop (HITL) review is mandatory to ensure code quality and security.

### Guidelines
- **Privacy First:** This app is designed to be 100% offline. Never introduce external API calls or telemetry that could compromise user transaction data.
- **Test First:** Ensure any new features or logic are thoroughly tested before submitting your PR.
- **Code Style:** Keep the UI logic in `app.py` clean.
- **UI/UX:** We prioritize a minimalistic, simple interface. Do not add complex developer toggles to the main UI without discussion.
- **Pull Requests:** Open an issue first to discuss major architectural changes before submitting a PR.
