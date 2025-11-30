import streamlit as st
import os
import requests

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def ask_gemini(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    resp = requests.post(url, json=payload)
    if resp.status_code != 200:
        return f"ERROR: {resp.status_code}\n{resp.text}"

    try:
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    except:
        return resp.text


# ----------------- STREAMLIT UI --------------------

st.set_page_config(page_title="Smart Researcher", layout="wide")
st.title("AI Researcher (Simplified)")

topic = st.text_input("Enter topic to research:")

if st.button("Run Research"):
    if not topic.strip():
        st.warning("Enter a topic first.")
        st.stop()

    st.write("### Gathering information...")

    prompt = f"""
    Search the web and gather the most accurate information about:

    **{topic}**

    Then produce:

    - Executive summary
    - Key points
    - Deep dive explanation
    - Final insights

    Keep everything factual and concise.
    """

    output = ask_gemini(prompt)

    st.write("## 📘 Research Output")
    st.write(output)

st.markdown("Built with ❤️ — ARENA")
