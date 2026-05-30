import streamlit as st
import datetime
from google import genai
from google.genai import types

# 1. Page Configuration & UI
st.set_page_config(page_title="CivicGuide AI", page_icon="🗳️", layout="wide")
st.title("🗳️ CivicGuide: Interactive Election Assistant")
st.caption("Your clear, step-by-step guide to understanding the electoral process.")

# 2. Interactive Election Timeline Tool
def get_timeline(election_date_str):
    try:
        elec_date = datetime.datetime.strptime(election_date_str, "%Y-%m-%d")
        return {
            "Voter Registration Closes (30 Days Prior)": (elec_date - datetime.timedelta(days=30)).strftime("%Y-%m-%d"),
            "Absentee Ballot Request Deadline (14 Days Prior)": (elec_date - datetime.timedelta(days=14)).strftime("%Y-%m-%d"),
            "Election Day": election_date_str
        }
    except:
        return None

# Sidebar interface for dynamic deadlines
st.sidebar.header("🗓️ Generate Your Election Timeline")
target_date = st.sidebar.text_input("Enter Election Date (YYYY-MM-DD):", value="2026-11-03")
if target_date:
    schedule = get_timeline(target_date)
    if schedule:
        for milestone, date in schedule.items():
            st.sidebar.info(f"**{milestone}** \n 📅 {date}")

# 3. GenAI Chat Assistant Setup
try:
    # Safely pulling the API key from Streamlit's secure dashboard secrets
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "model", "text": "Hello! I am your Election Assistant. Ask me anything about voter registration, eligibility, or how the voting process steps work!"}
        ]

    # Render conversational layout
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["text"])

    # Handle active user input
    if user_input := st.chat_input("Ask about the election process..."):
        with st.chat_message("user"):
            st.write(user_input)
        st.session_state.messages.append({"role": "user", "text": user_input})

        # Structured directive guiding conversational flow and readability
        sys_instruction = "You are an Election Process Education Assistant. Break down complex bureaucratic steps into short, numbered, bolded, easy-to-follow markdown points. End with a brief follow-up question."
        
        contents = [types.Content(role="user" if m["role"]=="user" else "model", parts=[types.Part.from_text(text=m["text"])]) for m in st.session_state.messages]

        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=sys_instruction, temperature=0.3)
        )

        with st.chat_message("model"):
            st.write(response.text)
        st.session_state.messages.append({"role": "model", "text": response.text})

except Exception as e:
    st.error("Please configure your Gemini API Key in the Streamlit Secrets panel to activate the AI.")