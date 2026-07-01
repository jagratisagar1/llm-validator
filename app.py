"""
LLM Output Validator — Streamlit UI
-------------------------------------
This app shows how to get structured, reliable output from an LLM.
The user types a prompt; we always get back a clean MovieReview object.
"""

import os
import streamlit as st
from validator import get_structured_review, MovieReview

st.set_page_config(page_title="🎬 Movie Review AI", page_icon="🎬")

# --- API Key Setup ---
def setup_api_key():
    st.sidebar.title("🔑 API Configuration")
    
    # Try loading from .env file in current or parent directory
    for path in [".env", "../.env"]:
        if os.path.exists(path):
            try:
                with open(path, "r") as f:
                    for line in f:
                        line_stripped = line.strip()
                        if line_stripped.startswith("OPENAI_API_KEY="):
                            key = line_stripped.split("=", 1)[1].strip().strip('"').strip("'")
                            if key and key != "sk-...":
                                os.environ["OPENAI_API_KEY"] = key
                        elif line_stripped.startswith("GEMINI_API_KEY=") or line_stripped.startswith("GOOGLE_API_KEY="):
                            key = line_stripped.split("=", 1)[1].strip().strip('"').strip("'")
                            if key and not key.startswith("your-"):
                                os.environ["GEMINI_API_KEY"] = key
                                os.environ["GOOGLE_API_KEY"] = key
            except Exception:
                pass

    provider = st.sidebar.selectbox(
        "LLM Provider",
        ["Google Gemini", "OpenAI"],
        key="llm_provider_select"
    )
    st.session_state.llm_provider = provider

    if provider == "OpenAI":
        env_key = os.environ.get("OPENAI_API_KEY", "")
        has_env_key = env_key and env_key != "sk-..."
        
        if "openai_api_key" in st.session_state and st.session_state.openai_api_key:
            os.environ["OPENAI_API_KEY"] = st.session_state.openai_api_key
            st.sidebar.success("🔑 OpenAI API Key is active (from user input).")
            if st.sidebar.button("Clear Saved Key"):
                st.session_state.openai_api_key = ""
                if "openai_api_key_input" in st.session_state:
                    st.session_state.openai_api_key_input = ""
                st.rerun()
            return True
            
        if not has_env_key:
            st.sidebar.warning("⚠️ OpenAI API key is missing or set to placeholder.")
            user_key = st.sidebar.text_input("Enter OpenAI API Key", type="password", key="openai_api_key_input")
            if user_key:
                st.session_state.openai_api_key = user_key
                os.environ["OPENAI_API_KEY"] = user_key
                st.rerun()
                return True
            else:
                st.warning("👈 Please enter a valid OpenAI API key in the sidebar to proceed.")
                st.stop()
                return False
        else:
            st.sidebar.success("🔑 OpenAI API Key is active.")
            override_key = st.sidebar.text_input("Override OpenAI Key (optional)", type="password", key="openai_api_key_override")
            if override_key:
                st.session_state.openai_api_key = override_key
                os.environ["OPENAI_API_KEY"] = override_key
                st.rerun()
            return True
            
    elif provider == "Google Gemini":
        env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")
        has_env_key = env_key and not env_key.startswith("your-")
        
        if "gemini_api_key" in st.session_state and st.session_state.gemini_api_key:
            os.environ["GEMINI_API_KEY"] = st.session_state.gemini_api_key
            os.environ["GOOGLE_API_KEY"] = st.session_state.gemini_api_key
            st.sidebar.success("🔑 Gemini API Key is active (from user input).")
            if st.sidebar.button("Clear Saved Key"):
                st.session_state.gemini_api_key = ""
                if "gemini_api_key_input" in st.session_state:
                    st.session_state.gemini_api_key_input = ""
                st.rerun()
            return True
            
        if not has_env_key:
            st.sidebar.warning("⚠️ Gemini API key is missing.")
            user_key = st.sidebar.text_input("Enter Gemini API Key", type="password", key="gemini_api_key_input")
            if user_key:
                st.session_state.gemini_api_key = user_key
                os.environ["GEMINI_API_KEY"] = user_key
                os.environ["GOOGLE_API_KEY"] = user_key
                st.rerun()
                return True
            else:
                st.info("💡 You can get a free Gemini API key from [Google AI Studio](https://aistudio.google.com/).")
                st.warning("👈 Please enter a valid Gemini API key in the sidebar to proceed.")
                st.stop()
                return False
        else:
            st.sidebar.success("🔑 Gemini API Key is active.")
            override_key = st.sidebar.text_input("Override Gemini Key (optional)", type="password", key="gemini_api_key_override")
            if override_key:
                st.session_state.gemini_api_key = override_key
                os.environ["GEMINI_API_KEY"] = override_key
                os.environ["GOOGLE_API_KEY"] = override_key
                st.rerun()
            return True

setup_api_key()

st.title("🎬 Movie Review AI")
st.write("Ask for a review of any movie. The AI will return a structured response every time.")

# --- User input ---
user_prompt = st.text_area(
    "Your prompt",
    placeholder='e.g. "Review the movie Inception"',
    height=100,
)

if st.button("🎬 Get Review"):
    if not user_prompt.strip():
        st.error("Please enter a prompt first.")
    else:
        with st.spinner("🤖 Asking the AI..."):
            try:
                review = get_structured_review(user_prompt, provider=st.session_state.llm_provider)
                st.success("✅ Got a valid structured response!")

                # --- Display the structured fields ---
                col1, col2 = st.columns(2)
                with col1:
                    # st.metric shows a number with a label — great for scores
                    st.metric("🎬 Movie", review.title)
                with col2:
                    st.metric("⭐ Rating", f"{review.rating} / 10")

                st.write("### 📝 Summary")
                st.write(review.summary)

                col3, col4 = st.columns(2)
                with col3:
                    st.write("### ✅ Pros")
                    for pro in review.pros:
                        st.success(f"👍 {pro}")

                with col4:
                    st.write("### ❌ Cons")
                    for con in review.cons:
                        st.warning(f"👎 {con}")

            except Exception as e:
                # All 3 retries failed
                st.error(f"❌ Failed to get a valid response after 3 attempts.\n\nError: {e}")
