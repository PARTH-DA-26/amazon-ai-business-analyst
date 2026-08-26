import streamlit as st
import google.generativeai as genai
import mysql.connector
import pandas as pd
from config import GEMINI_API_KEY, DB_CONFIG

# Connect to Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-3.6-flash")

# Connect to MySQL
db = mysql.connector.connect(**DB_CONFIG)
cursor = db.cursor()

TABLE_SCHEMA = """
Table name: sales
Columns:
- order_id (text, unique order number)
- order_date (date)
- status (text, e.g. 'Shipped', 'Cancelled')
- category (text, product category)
- size (text, clothing size)
- qty (integer, quantity ordered)
- amount (decimal, revenue in INR)
- city (text)
- state (text)
- is_b2b (0 or 1, whether it's a business order)
"""

def ask_question(question):
    prompt = f"""
You are a SQL expert. Given this table schema:
{TABLE_SCHEMA}

Write a single MySQL query to answer this question: "{question}"

Rules:
- Only return the raw SQL query, nothing else (no explanation, no markdown, no ```sql).
- Always exclude rows where amount = 0 unless the question is specifically about cancelled or zero-amount orders.
"""
    response = model.generate_content(prompt)
    sql_query = response.text.strip().strip("```sql").strip("```").strip()

    cursor.execute(sql_query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    explain_prompt = f"""
A business user asked this question: "{question}"

Here is the data that answers it:
Columns: {columns}
Rows: {results}

Write a short, clear explanation (3-5 sentences) in plain business English.
Mention specific numbers from the data. Always use the Indian Rupee symbol (₹) for
any money values, never dollars ($). Format larger numbers using Indian units where
natural (e.g. lakh, crore) since this is Indian sales data.
Do not just describe the table structure - actually explain what the numbers mean
for the business.
"""
    explanation = model.generate_content(explain_prompt)

    return sql_query, results, columns, explanation.text.strip()

# ---------- Page setup ----------
st.set_page_config(page_title="AI Business Analyst Assistant", page_icon="📊", layout="wide")

# ---------- Custom styling ----------
st.markdown("""
<style>
.main {
    background-color: #f5f7fa;
}
.big-title {
    font-size: 2.2rem;
    font-weight: 800;
    color: #1a1a2e;
    margin-bottom: 0px;
}
.subtitle {
    color: #555;
    font-size: 1.05rem;
    margin-bottom: 25px;
}
.insight-box {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 25px;
    border-radius: 15px;
    color: white;
    font-size: 1.05rem;
    line-height: 1.6;
    box-shadow: 0 8px 20px rgba(0,0,0,0.15);
}
.metric-card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.08);
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ---------- Header ----------
st.markdown('<p class="big-title">📊 AI Business Analyst Assistant</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Ask a business question about the Amazon sales data in plain English — powered by Gemini + MySQL.</p>', unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.header("ℹ️ About this tool")
    st.write("This assistant converts your question into SQL, runs it against a real Amazon sales database (121,000+ orders), and explains the result in plain business language.")
    st.divider()
    st.subheader("💡 Try asking:")
    st.write("- Why did revenue drop in June compared to April?")
    st.write("- Which state generates the most revenue?")
    st.write("- What percentage of orders get cancelled?")
    st.write("- Compare B2B vs B2C average order value")

# ---------- Main input ----------
col1, col2 = st.columns([4, 1])
with col1:
    question = st.text_input("Your question:", placeholder="e.g. Why did revenue drop in June compared to April?", label_visibility="collapsed")
with col2:
    ask_clicked = st.button("🔍 Ask", use_container_width=True)

st.divider()

if ask_clicked and question:
    with st.spinner("Analyzing your data..."):
        try:
            sql_query, results, columns, explanation = ask_question(question)
            df = pd.DataFrame(results, columns=columns)

            # Quick stat cards, if numeric columns exist
            numeric_cols = df.select_dtypes(include="number").columns.tolist()
            if numeric_cols:
                stat_cols = st.columns(min(len(numeric_cols), 4))
                for i, col in enumerate(numeric_cols[:4]):
                    with stat_cols[i]:
                        st.metric(label=col.replace("_", " ").title(), value=f"{df[col].sum():,.0f}")

            st.markdown("### 💡 Business Insight")
            st.markdown(f'<div class="insight-box">{explanation}</div>', unsafe_allow_html=True)

            st.markdown("### 📈 Visual Breakdown")
            # Try to auto-chart: first text column as category, first numeric column as value
            text_cols = df.select_dtypes(exclude="number").columns.tolist()
            if text_cols and numeric_cols:
                chart_df = df[[text_cols[0], numeric_cols[0]]].set_index(text_cols[0])
                st.bar_chart(chart_df)
            else:
                st.info("No chartable columns found for this result.")

            col_a, col_b = st.columns(2)
            with col_a:
                with st.expander("🔍 Generated SQL query"):
                    st.code(sql_query, language="sql")
            with col_b:
                with st.expander("📋 Raw data"):
                    st.dataframe(df, use_container_width=True)

        except Exception as e:
            st.error(f"Something went wrong: {e}")
else:
    st.info("👆 Type a question above and click **Ask** to get started.")