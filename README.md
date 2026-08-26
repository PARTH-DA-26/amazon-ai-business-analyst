# 📊 AI Business Analyst Assistant

An AI-powered tool that lets you ask business questions in plain English about Amazon sales data — and get back a SQL query, the real results, and a plain-language business explanation.

**Example:** Ask *"Why did revenue drop in June compared to April?"* and get back a category-by-category breakdown showing that Set and Kurta sales declined sharply, partially offset by Western Dress growth — all generated automatically from a natural language question.

---

## 🎯 The Problem

Business teams constantly need answers from data ("why did X happen?", "which category is underperforming?") but rely on analysts to manually write SQL and build reports. This tool automates that first step: turning a plain English question into a working SQL query, running it against a real database, and explaining the result the way an analyst would.

## 🛠️ How It Works

1. **User asks a question** in plain English (e.g. "Which state generates the most revenue?")
2. **Gemini (LLM) converts the question into SQL**, using the database schema as context
3. **The SQL runs against a real MySQL database** (121,000+ real Amazon India order records)
4. **The results are sent back to Gemini** with a second prompt, asking it to explain the numbers in plain business language (with correct currency formatting — ₹, lakh, crore)
5. **Everything is displayed in a Streamlit web dashboard** — the insight, an auto-generated chart, and the underlying SQL/data for transparency

## 📦 Tech Stack

- **Python** — core logic
- **MySQL** — database (121,180 real Amazon India sales orders, March–June 2022)
- **Google Gemini API** — natural language → SQL, and results → plain English explanation
- **Streamlit** — web interface
- **Pandas** — data handling for charts and tables

## 📊 About the Dataset

Real Amazon India sales order data (publicly available, sourced from Kaggle's "Unlock Profits with E-Commerce Sales Data"). It includes order date, product category, size, quantity, revenue amount, shipping city/state, order status, and B2B/B2C flag.

**Note on data quality:** Like most real-world business data, this dataset isn't perfectly clean — roughly 2% of rows have ₹0 amounts (cancelled orders that never charged), and around 9% of order IDs are duplicated (multi-item orders). These were identified and handled explicitly in the SQL logic (e.g. `WHERE amount > 0` filters) rather than silently ignored.

## 🚀 Running It Locally

1. Clone this repo
2. Install dependencies:
   ```
   pip install google-generativeai mysql-connector-python streamlit pandas
   ```
3. Set up a `config.py` file (not included, see `config.example.py`) with your own:
   - Gemini API key (free tier available at [aistudio.google.com](https://aistudio.google.com))
   - MySQL connection details
4. Load the dataset into a MySQL table called `sales` (schema in `main.py`)
5. Run the app:
   ```
   python -m streamlit run app.py
   ```

## 💡 Example Questions to Try

- Why did revenue drop in June compared to April?
- Which state generates the most revenue?
- What percentage of orders get cancelled?
- Compare B2B vs B2C average order value
- Which category has the highest average order value?

## ⚠️ Known Limitations

- Text-to-SQL accuracy depends on how clearly the question is phrased — ambiguous questions can produce imperfect queries. This was validated by comparing AI-generated SQL against manually written queries on the same questions.
- The free Gemini API tier has daily rate limits, which is fine for demo/portfolio use but would need a paid tier for production traffic.
- Currently supports a single table (`sales`) — extending to multi-table joins would need schema updates to the prompt.

## 📈 What I Learned Building This

- Writing and validating SQL manually first (aggregate functions, `GROUP BY`, `CASE WHEN` pivots) before trusting AI-generated queries against it
- Prompt design for structured output (constraining an LLM to return only raw SQL, no markdown/explanation)
- Handling real-world data quality issues (zero-amount rows, duplicate order IDs) instead of assuming clean input
- Building a two-step AI pipeline (generate SQL → explain results) rather than a single call
- Basic Streamlit dashboard design (metrics, charts, expandable sections)

---

*Built by Parth Marwah — [LinkedIn](https://linkedin.com/in/parth-marwah-686b55246)*
