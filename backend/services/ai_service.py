from config import GEMINI_API_KEY, GEMINI_MODEL


def explain_failures(summary, failed_links):
    if not GEMINI_API_KEY:
        return "AI analysis is disabled. Add GEMINI_API_KEY to backend/.env to enable failure explanations."
    try:
        from google import genai
        client = genai.Client(api_key=GEMINI_API_KEY)
        prompt = ("Explain these website QA results in plain language. Do not claim a cause that is not proven. "
                  "Give likely causes and practical next checks.\nSummary: " + str(summary) +
                  "\nFailed links: " + str(failed_links[:20]))
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return response.text or "AI returned an empty explanation."
    except Exception as exc:
        return f"AI analysis unavailable: {str(exc)[:250]}"
