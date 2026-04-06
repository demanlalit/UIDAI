import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-1.5-flash")


def generate_ai_summary(df):
    try:
        data_sample = df.head(20).to_string()

        prompt = f"""
        Analyze this UIDAI dataset:

        {data_sample}

        Give:
        - key insights
        - trends
        - anomalies

        Keep it short.
        """

        response = model.generate_content(prompt)
        return response.text

    except Exception as e:
        return f"AI Error: {str(e)}"