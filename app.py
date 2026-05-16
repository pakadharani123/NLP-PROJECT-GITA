import streamlit as st
import random
import html
from geetha import gita_life_answer
from streamlit_mic_recorder import speech_to_text

from auth import register_user, authenticate_user
from db import (
    create_session, get_user_sessions, 
    add_message_to_session
)

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="Gita Life Guide", 
    page_icon="🕉️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- STYLING ----------------
def apply_premium_styles():
    css = """<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&family=Playfair+Display:ital,wght@0,600;1,600&display=swap" rel="stylesheet">
<style>
.stApp { 
    background: radial-gradient(circle at top right, #1a1a2e, #0f0f1a);
    color: #e0e0e0; 
    font-family: 'Outfit', sans-serif;
}
.header-container { 
    text-align: center; 
    padding: 60px 0 40px 0;
    background: radial-gradient(circle at center, rgba(255, 153, 51, 0.15) 0%, transparent 70%);
    animation: fadeIn 1.2s ease-out;
}
.main-title { 
    font-family: 'Playfair Display', serif !important;
    font-size: 4rem !important; 
    font-weight: 700 !important;
    background: linear-gradient(90deg, #FFD700, #FF8C00, #FFD700);
    background-size: 200% auto;
    -webkit-background-clip: text; 
    -webkit-text-fill-color: transparent;
    animation: shine 3s linear infinite;
    margin-bottom: 10px !important;
    filter: drop-shadow(0px 4px 10px rgba(255, 140, 0, 0.4));
}
.sub-title {
    font-size: 1.2rem;
    color: #bdc3c7;
    font-style: italic;
    letter-spacing: 1px;
}
.glass-card {
    background: rgba(28, 33, 40, 0.6);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 215, 0, 0.1);
    border-radius: 24px;
    padding: 30px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    margin-bottom: 25px;
}
.chat-container { max-width: 900px; margin: auto; padding: 20px; }
.bubble { 
    padding: 16px 22px; 
    border-radius: 20px; 
    margin-bottom: 15px; 
    line-height: 1.6; 
    font-size: 1.05rem;
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    max-width: 80%;
    animation: slideUp 0.4s ease-out;
}
.user-bubble { 
    background: linear-gradient(135deg, #FF9933 0%, #E67E22 100%); 
    color: white; 
    margin-left: auto; 
    border-bottom-right-radius: 4px;
    text-align: left;
}
.assistant-bubble { 
    background: rgba(45, 52, 64, 0.8); 
    border: 1px solid rgba(255, 215, 0, 0.15); 
    color: #F5F5F5; 
    margin-right: auto; 
    border-bottom-left-radius: 4px;
}
.insight-card { 
    background: rgba(255, 153, 51, 0.08);
    border-left: 4px solid #FF9933; 
    padding: 20px; 
    border-radius: 12px; 
    margin-bottom: 30px;
    font-style: italic;
    display: flex;
    align-items: center;
    gap: 15px;
    animation: fadeIn 1.5s ease-in;
}
.stButton>button { 
    background: linear-gradient(90deg, #FF9933, #FF8C00) !important;
    color: white !important; 
    border: none !important;
    border-radius: 12px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
}
.stButton>button:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 10px 20px rgba(255, 140, 0, 0.3) !important;
}
[data-testid="stSidebar"] { 
    background: linear-gradient(180deg, #161B22 0%, #0D1117 100%) !important; 
    border-right: 1px solid rgba(255, 215, 0, 0.05); 
}
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes slideUp { from { transform: translateY(20px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
@keyframes shine { to { background-position: 200% center; } }
.stChatInputContainer {
    padding-bottom: 20px !important;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>"""
    st.markdown(css, unsafe_allow_html=True)

# ---------------- LOGIC ----------------
def is_relevant_query(text):
    text = text.lower().strip()
    relevant = ["life", "feel", "sad", "confuse", "stress", "career", "future", "decision", "family", "help", "what should", "peace", "anger", "fear", "happy"]
    return any(w in text for w in relevant) or len(text) > 40

# ---------------- SESSION STATE ----------------
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "user" not in st.session_state: st.session_state.user = None
if "chat_history" not in st.session_state: st.session_state.chat_history = []
if "session_id" not in st.session_state: st.session_state.session_id = None

# ---------------- UI COMPONENTS ----------------
def render_header():
    st.markdown("""<div class="header-container">
    <h1 class="main-title">Bhagavad-Gītā Life Guide</h1>
    <p class="sub-title">Eternal Wisdom for Modern Challenges</p>
</div>""", unsafe_allow_html=True)

# ---------------- AUTH PAGE ----------------
def show_auth_page():
    apply_premium_styles()
    render_header()
    
    _, auth_col, _ = st.columns([1, 1.2, 1])
    with auth_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])
        
        with tab1:
            email = st.text_input("Email", placeholder="your@email.com", key="login_email")
            password = st.text_input("Password", type="password", placeholder="••••••••", key="login_pass")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Sign In →", use_container_width=True):
                if not email or not password:
                    st.warning("Please fill in all fields")
                else:
                    success, result = authenticate_user(email, password)
                    if success: 
                        st.session_state.logged_in = True
                        st.session_state.user = result
                        st.rerun()
                    else: st.error(f"❌ {result}")
        
        with tab2:
            username = st.text_input("Username", placeholder="Arjuna", key="reg_user")
            reg_email = st.text_input("Email", placeholder="arjuna@kurukshetra.com", key="reg_email")
            reg_password = st.text_input("Password", type="password", placeholder="••••••••", key="reg_pass")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Create Account ✨", use_container_width=True):
                if not username or not reg_email or not reg_password:
                    st.warning("All fields are required")
                else:
                    success, err = register_user(username, reg_email, reg_password)
                    if success: st.success("✅ Account created! Please log in.")
                    else: st.error(f"❌ {err}")
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------- CHAT PAGE ----------------
def show_chat_page():
    apply_premium_styles()
    user = st.session_state.user
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 🙏 Namaste, {user['username']}")
        st.caption("Seeking clarity through the Gītā")
        
        if st.button("➕ New Consultation", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.session_id = None
            st.rerun()
            
        st.divider()
        st.subheader("📜 Recent Reflections")
        sessions = get_user_sessions(user['_id'])
        if not sessions:
            st.info("No past sessions found.")
        for s in sessions[:8]:
            title = s['title'][:25] + "..." if len(s['title']) > 25 else s['title']
            if st.button(f"✨ {title}", key=f"sess_{s['_id']}", use_container_width=True):
                st.session_state.session_id = s['_id']
                st.session_state.chat_history = [(m['role'], m['content']) for m in s['messages']]
                st.rerun()
        
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()

    # Main Area
    render_header()
    
    insights = [
        "Focus on your action, not the results.",
        "Change is the universe's law.",
        "You are what your belief is.",
        "A steady mind leads to peace.",
        "Inner strength comes from within.",
        "Perform your duty without attachment.",
        "The mind is a friend for those who have conquered it."
    ]
    
    # Message display
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    if not st.session_state.chat_history:
        st.markdown(f'<div class="insight-card">🕯️ <b>Today\'s Wisdom:</b> {random.choice(insights)}</div>', unsafe_allow_html=True)
        st.info("Ask about a situation, a feeling, or a choice you're facing. Krishna's wisdom is here for you.")
    
    for role, msg in st.session_state.chat_history:
        cls = "user-bubble" if role == "user" else "assistant-bubble"
        content = msg.replace("\n", "<br>")
        st.markdown(f'<div class="bubble {cls}">{content}</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

    # Input area (Sticky bottom-ish)
    st.markdown("<br><br><br>", unsafe_allow_html=True) # Spacer
    
    # Voice Input Row
    v_col, i_col = st.columns([1, 10])
    with v_col:
        voice_val = speech_to_text(
            start_prompt="🎤", 
            stop_prompt="🛑", 
            language='en', 
            use_container_width=True, 
            key='voice_input'
        )
    
    with i_col:
        u_input = st.chat_input("Share what is on your mind...")
    
    final_input = u_input or voice_val
    
    if final_input:
        if is_relevant_query(final_input):
            if st.session_state.session_id is None:
                st.session_state.session_id = create_session(user['_id'], final_input[:30])
            
            st.session_state.chat_history.append(("user", final_input))
            add_message_to_session(st.session_state.session_id, "user", final_input)
            
            with st.spinner("🕊️ Consulting eternal wisdom..."):
                ans = gita_life_answer(final_input, st.session_state.chat_history)
                
            st.session_state.chat_history.append(("assistant", ans))
            add_message_to_session(st.session_state.session_id, "assistant", ans)
            st.rerun()
        else:
            st.warning("⚠️ Divine wisdom is best sought for personal growth and life's dilemmas. Please share a feeling or a concern.")

# ---------------- MAIN ----------------
if not st.session_state.logged_in:
    show_auth_page()
else:
    show_chat_page()
