from google import genai

client = genai.Client(api_key="AIzaSyBLrjD2GEWd8BWliBSdba3TyJn66iRmvMg")


def generate_ai_summary(df):
    try:
        sample = df.head(20).to_string()

        prompt = f"""
        Analyze this UIDAI dataset:

        {sample}

        Give:
        - key insights
        - trends
        - anomalies

        Keep it short and clear.
        """

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt,
        )

        return response.text

    except Exception as e:
        return f"AI Error: {str(e)}"