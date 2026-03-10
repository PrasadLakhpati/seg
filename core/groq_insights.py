# from openai import OpenAI
# import base64
# import os

# client = OpenAI(
#     api_key="",
#     base_url="https://api.groq.com/openai/v1"
# )

# def get_chart_insights(image_bytes, prompt=None):
#     if prompt is None:
#         prompt = """
#         You are a senior data analyst.
#         Explain hidden patterns, trends, anomalies, and business insights from this chart.
#         Keep it concise and actionable.
#         """

#     base64_image = base64.b64encode(image_bytes).decode("utf-8")

#     response = client.chat.completions.create(
#         model="llama-3.2-11b-vision-preview",
#         messages=[
#             {
#                 "role": "user",
#                 "content": [
#                     {"type": "text", "text": prompt},
#                     {
#                         "type": "image_url",
#                         "image_url": {
#                             "url": f"data:image/png;base64,{base64_image}"
#                         },
#                     },
#                 ],
#             }
#         ],
#         temperature=0.3,
#     )

#     return response.choices[0].message.content



from openai import OpenAI
import os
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