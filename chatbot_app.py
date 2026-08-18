import os
import random
import streamlit as st
from google import genai

responses = {
    "greeting": [
        "Hello! How can I help you today?",
        "Hi there! What can I do for you?",
        "Hey! Good to see you.",
    ],
    "how_are_you": [
        "I'm just a program, but I'm running fine. How about you?",
        "Doing well, thanks for asking!",
    ],
    "name": [
        "I'm a simple rule-based chatbot.",
        "You can call me Bot.",
    ],
    "help": [
        "I can chat about greetings, how I'm doing, my name, and I can tell a joke. "
        "Anything outside that gets passed to Gemini.",
        "Ask me something simple, or something harder, I'll figure it out.",
    ],
    "thanks": [
        "You're welcome!",
        "Anytime.",
    ],
    "joke": [
        "Why do programmers prefer dark mode? Because light attracts bugs.",
        "I would tell you a UDP joke, but you might not get it.",
        "There are 10 types of people: those who understand binary and those who don't.",
    ],
}

intent_triggers = {
    "hello": "greeting",
    "hi": "greeting",
    "hey": "greeting",
    "how are you": "how_are_you",
    "how are you doing": "how_are_you",
    "what is your name": "name",
    "what's your name": "name",
    "who are you": "name",
    "help": "help",
    "what can you do": "help",
    "thanks": "thanks",
    "thank you": "thanks",
    "joke": "joke",
    "tell me a joke": "joke",
    "make me laugh": "joke",
}

exit_commands = {"exit", "quit", "bye", "goodbye"}
fallback = "I couldn't reach Gemini for that one, and I don't have a fixed rule for it either. Try again or type 'help'."

# --- Gemini client setup ---
# Locally: reads from an environment variable you set in the terminal.
# On Streamlit Community Cloud: reads from st.secrets instead, if present.
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", None)
client = genai.Client(api_key=api_key) if api_key else None


def normalize(raw_input):
    return raw_input.lower().strip()


def match_rule(user_input):
    words = user_input.split()
    intent = intent_triggers.get(user_input)

    if intent is None:
        for trigger, mapped_intent in intent_triggers.items():
            trigger_words = trigger.split()
            if len(trigger_words) == 1:
                if trigger in words:
                    intent = mapped_intent
                    break
            else:
                if trigger in user_input:
                    intent = mapped_intent
                    break

    if intent is None:
        return None

    return random.choice(responses[intent])


def ask_gemini(user_input):
    if client is None:
        return "Gemini fallback is off, GEMINI_API_KEY is not set."

    try:
        result = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_input,
        )
        return result.text.strip()
    except Exception as e:
        print("Gemini error:", repr(e))
        return fallback


def get_response(user_input):
    rule_reply = match_rule(user_input)
    if rule_reply is not None:
        return rule_reply
    return ask_gemini(user_input)


# --- Streamlit UI ---
st.set_page_config(page_title="Hybrid Chatbot", page_icon="💬")
st.title("Hybrid Chatbot")
st.caption("Fixed intent rules first, Gemini for everything else.")

if client is None:
    st.warning("GEMINI_API_KEY not set. Rule-based replies only until it's configured.")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "ended" not in st.session_state:
    st.session_state.ended = False

for role, text in st.session_state.messages:
    with st.chat_message(role):
        st.write(text)

if st.session_state.ended:
    st.info("Conversation ended. Refresh the page to start a new one.")
else:
    user_input = st.chat_input("Type a message...")

    if user_input:
        cleaned = normalize(user_input)
        st.session_state.messages.append(("user", user_input))

        if cleaned in exit_commands:
            reply = "Goodbye!"
            st.session_state.messages.append(("assistant", reply))
            st.session_state.ended = True
        elif not cleaned:
            reply = fallback
            st.session_state.messages.append(("assistant", reply))
        else:
            reply = get_response(cleaned)
            st.session_state.messages.append(("assistant", reply))

        st.rerun()
