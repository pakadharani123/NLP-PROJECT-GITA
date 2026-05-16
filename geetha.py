import time
import os
import streamlit as st
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from google import genai
from google.genai.errors import ClientError, ServerError

# ---------------- API KEY ----------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

@st.cache_resource
def get_genai_client():
    return genai.Client(api_key=api_key)

# ---------------- CACHED DATA LOADING ----------------
@st.cache_resource
def load_and_index_gita():
    pdf_path = "Bhagavad-gita-As-It-Is.pdf"
    if not os.path.exists(pdf_path):
        # Return empty/dummy data if file is missing
        return None, None, ["Gita content not found. Please ensure the PDF is in the directory."]
    
    try:
        reader = PdfReader(pdf_path)
        gita_text = ""
        # Process in chunks of pages to avoid memory spikes
        for page in reader.pages:
            text = page.extract_text()
            if text:
                gita_text += text + "\n"
        
        # Chunking logic
        def chunk_text(text, size=250, overlap=50):
            words = text.split()
            return [
                " ".join(words[i:i + size])
                for i in range(0, len(words), size - overlap)
            ]
        
        chunks = chunk_text(gita_text)
        
        # Embeddings
        embed_model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = embed_model.encode(chunks, show_progress_bar=False)
        embeddings = np.array(embeddings).astype("float32")
        
        # FAISS Index
        index = faiss.IndexFlatL2(embeddings.shape[1])
        index.add(embeddings)
        
        return embed_model, index, chunks
    except Exception as e:
        print(f"Error loading Gita PDF: {e}")
        return None, None, [f"Error loading Gita: {str(e)}"]

# Initial call to start loading (will be cached)
# These will be fetched by functions later
# ---------------- RETRIEVE CONTEXT ----------------
def retrieve_gita_context(question, k=5):
    embed_model, index, chunks = load_and_index_gita()
    if not index or not embed_model:
        return chunks[0] if chunks else "Context unavailable."
        
    q_vec = embed_model.encode([question]).astype("float32")
    _, ids = index.search(q_vec, k)
    return "\n\n".join([chunks[i] for i in ids[0]])

# ---------------- INTELLIGENCE UTILS ----------------
def detect_dharma(text):
    text = text.lower()
    keywords = {
        "Responsibility": ["duty", "family", "parent", "work", "office", "should i", "must"],
        "Growth": ["learn", "improve", "better", "career", "future", "skill", "study"],
        "Discipline": ["routine", "habit", "morning", "consistently", "practice", "meditation"],
        "Courage": ["fear", "scared", "scary", "risk", "bold", "fight", "brave"],
        "Detachment": ["loss", "result", "outcome", "expect", "money", "fame"]
    }
    for dharma, keys in keywords.items():
        if any(k in text for k in keys):
            return dharma
    return "Self-Realization"

def detect_emotion(text):
    text = text.lower()
    keywords = {
        "Sadness": ["sad", "crying", "unhappy", "low", "pain", "hurt", "grief"],
        "Confusion": ["confused", "don't know", "choice", "what to do", "stuck", "maybe", "vs", "or"],
        "Stress": ["stressed", "anxious", "worried", "pressure", "burden", "tension"],
        "Motivation": ["ready", "excited", "happy", "let's go", "goal", "success", "winner"],
        "Anger": ["angry", "hate", "unfair", "frustrated", "kill", "revenge"]
    }
    for emotion, keys in keywords.items():
        if any(k in text for k in keys):
            return emotion
    return "Neutral"

def get_fallback_guidance(question, emotion, dharma):
    fallbacks = {
        "Confusion": "In moments of doubt, remember your duty. Focus on the action, not the fruits. Perform your prescribed duties without attachment.",
        "Sadness": "The soul is neither born nor does it die. This grief is temporary. Rise above the dualities of pleasure and pain.",
        "Stress": "Calm your mind through steady devotion. Do not let the results of your actions disturb your inner peace.",
        "Motivation": "Channel your energy towards selfless service. Let your work be an offering to the divine for the highest good.",
    }
    msg = fallbacks.get(emotion, "Treat every situation as an opportunity to practice equanimity. Focus on your dharma and act with a clear mind.")
    return f"✨ [Gita Offline Guidance]\n\n{msg}\n\n(Note: Gemini is currently unavailable, but the Gita's wisdom never fails.)"

# ---------------- MAIN FUNCTION ----------------
def gita_life_answer(question: str, history, arjuna_mode=False) -> str:
    emotion = detect_emotion(question)
    dharma = detect_dharma(question)
    
    formatted_history = "\n".join(
        [f"{role.upper()}: {msg}" for role, msg in history]
    )

    context = retrieve_gita_context(question)
    client = get_genai_client()

    if arjuna_mode:
        prompt = f"""
You are the Divine Charioteer Krishna, helping the user (Arjuna) through a critical life decision.
User is currently feeling {emotion} and their path seems related to {dharma}.

The user's question involves a choice/conflict. Analyze it as follows:

1. SIMULATE PATH A:
   - Short-term impact
   - Long-term impact
   - Emotional state

2. SIMULATE PATH B:
   - Short-term impact
   - Long-term impact
   - Emotional state

3. THE GITA'S DIRECTION:
   - Apply specific Gita principles (e.g., Karma Yoga, Nishkama Karma).
   - Give a final, firm direction on which path aligns with Dharma.

Question: {question}
Gita Context: {context}

Response Rules:
- Use a wise, authoritative yet compassionate tone as the Divine Krishna.
- Be extremely specific about the outcomes.
- Format with clear sections: [Simulated Path A], [Simulated Path B], [Final Dharma].
- ALWAYS include a concluding section:
  Today's Action:
  1. [Step 1]
  2. [Step 2]
  3. [Step 3]
- Ensure steps are small, realistic, and directly based on the user's specific conflict.
"""
    else:
        prompt = f"""
You are a deeply insightful life guide inspired by Bhagavad-Gītā.
User Emotion Detected: {emotion}
User Dharma Focused: {dharma}

Internally think (DO NOT SHOW):
- What is the user feeling?
- What is their real problem?
- What principle from the Gita applies?
- What should they do NOW (clear dharma)?

Then respond naturally like a human mentor.

Conversation:
{formatted_history}

User:
{question}

Gita Knowledge:
{context}

Response rules:
- Start by clearly understanding their situation.
- Use Bhagavad-Gītā wisdom naturally.
- Give a CLEAR direction.
- Keep it 5–7 lines.
- ALWAYS include a concluding section:
  Today's Action:
  1. [Step 1]
  2. [Step 2]
  3. [Step 3]
- Ensure steps are small, realistic, and directly based on the user's specific problem.
"""

    # --- RETRY LOGIC FOR ERRORS ---
    max_retries = 2
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
                config={"temperature": 0.8}
            )
            return response.text.strip()

        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            # OFFLINE MODE FALLBACK
            return get_fallback_guidance(question, emotion, dharma)