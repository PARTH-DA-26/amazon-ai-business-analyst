import google.generativeai as genai
import mysql.connector
from config import GEMINI_API_KEY, DB_CONFIG

# Connect to Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-3.6-flash")

# Connect to MySQL
db = mysql.connector.connect(**DB_CONFIG)
cursor = db.cursor()

# This describes your table structure to the AI, so it knows what columns exist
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
    # Step 1: Ask Gemini to write SQL for this question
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

    print("\n--- Generated SQL ---")
    print(sql_query)

    # Step 2: Run that SQL against your real database
    cursor.execute(sql_query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    print("\n--- Result ---")
    print(columns)
    for row in results:
        print(row)

    # Step 3: Turn the raw result into a plain-English explanation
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

    print("\n--- Business Insight ---")
    print(explanation.text.strip())

    return sql_query, results, columns, explanation.text

# Interactive loop - keeps asking until you type 'exit'
if __name__ == "__main__":
    print("Ask me a business question about your Amazon sales data.")
    print("Type 'exit' to quit.\n")
    
    while True:
        question = input("Your question: ")
        if question.lower() == "exit":
            print("Goodbye!")
            break
        try:
            ask_question(question)
        except Exception as e:
            print(f"\nSomething went wrong: {e}")
        print("\n" + "-"*50 + "\n")