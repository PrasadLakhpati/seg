from openai import OpenAI
import streamlit as st

client = OpenAI(
    api_key=st.secrets["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1"
)

def get_chart_insights_from_data(title, labels, values):
    prompt = f"""
You are a senior business analyst.

Chart Title: {title}
Labels: {labels}
Values: {values}

Give:
- Key insights
- Hidden patterns
- Business recommendations
- Risks if any

Keep it concise and executive-friendly.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # ✅ WORKING MODEL
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )

    return response.choices[0].message.content