# ui/app.py  -- ARENA: Smart Dynamic Research Assistant UI
import os, json, requests, textwrap
import streamlit as st
from functools import lru_cache
from datetime import datetime

st.set_page_config(
    page_title="ARENA - AI Research Assistant", 
    layout="wide", 
    initial_sidebar_state="expanded",
    page_icon="🔬"
)

# ---------------- Enhanced Styling ----------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* Global theme */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        background-attachment: fixed;
    }
    
    /* Main content area background */
    .main .block-container {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 24px;
        padding: 2rem 3rem;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(10px);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    
    /* Hero header */
    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #4c1d95 0%, #5b21b6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
        text-shadow: 0 2px 10px rgba(76, 29, 149, 0.3);
    }
    
    .hero-subtitle {
        font-size: 1.25rem;
        color: #475569;
        font-weight: 600;
        margin-bottom: 2rem;
    }
    
    .creator-badge {
        display: inline-block;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 600;
        margin-bottom: 2rem;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    /* Modern card design */
    .research-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid rgba(102, 126, 234, 0.1);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .research-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    .research-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.2);
    }
    
    .card-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .card-description {
        color: #334155;
        font-size: 0.95rem;
        margin-bottom: 1.25rem;
        line-height: 1.6;
        font-weight: 500;
    }
    
    /* Section pills */
    .stRadio > div {
        background: #f8fafc;
        padding: 0.75rem;
        border-radius: 12px;
        border: 2px solid #e2e8f0;
    }
    
    .stRadio label {
        background: white !important;
        padding: 0.6rem 1.2rem !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s !important;
        border: 2px solid transparent !important;
    }
    
    .stRadio label:hover {
        background: #f1f5f9 !important;
        transform: translateY(-2px);
    }
    
    /* Result block */
    .result-content {
        background: #f8fafc;
        border-radius: 12px;
        padding: 1.5rem;
        color: #0f172a;
        line-height: 1.8;
        font-size: 1rem;
        white-space: pre-wrap;
        border-left: 4px solid #667eea;
        font-weight: 500;
    }
    
    /* Meta box */
    .meta-box {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid rgba(102, 126, 234, 0.1);
    }
    
    .meta-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .meta-item {
        padding: 0.75rem;
        background: #f8fafc;
        border-radius: 8px;
        margin-bottom: 0.75rem;
    }
    
    .meta-label {
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.25rem;
    }
    
    .meta-value {
        font-size: 1rem;
        color: #1e293b;
        font-weight: 600;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.4);
    }
    
    /* Input fields */
    .stTextInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #e2e8f0;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: all 0.2s;
        color: #0f172a !important;
        font-weight: 500 !important;
        background-color: white !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #94a3b8 !important;
        font-weight: 400 !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        color: #0f172a !important;
    }
    
    /* Fix label positioning */
    .stTextInput > label {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
        margin-bottom: 0.5rem !important;
        font-size: 0.95rem !important;
    }
    
    /* Fix helper text overlap */
    .stTextInput > div > div > div[data-baseweb="helper-text"] {
        display: none !important;
    }
    
    .stTextInput small {
        display: none !important;
    }
    
    /* Status messages */
    .stSuccess {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border-radius: 12px;
        padding: 1rem 1.5rem;
        border: none;
    }
    
    .stInfo {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border-radius: 12px;
        padding: 1rem 1.5rem;
        border: none;
    }
    
    /* Loading spinner */
    .stSpinner > div {
        border-color: #667eea !important;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem 0 1rem 0;
        color: #475569;
        font-size: 0.9rem;
        border-top: 2px solid #e2e8f0;
        margin-top: 3rem;
        font-weight: 500;
    }
    
    /* Emoji icons */
    .icon {
        font-size: 1.5rem;
    }
    
    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: visible !important;}
    
    /* Custom navbar */
    .custom-navbar {
        background: white;
        padding: 1rem 2rem;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        margin-bottom: 2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border: 1px solid rgba(102, 126, 234, 0.1);
    }
    
    .navbar-brand {
        font-size: 1.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #4c1d95 0%, #5b21b6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .navbar-links {
        display: flex;
        gap: 1.5rem;
        align-items: center;
    }
    
    .navbar-link {
        color: #475569;
        font-weight: 600;
        font-size: 0.9rem;
        text-decoration: none;
        transition: all 0.2s;
        padding: 0.5rem 1rem;
        border-radius: 8px;
    }
    
    .navbar-link:hover {
        background: #f1f5f9;
        color: #5b21b6;
    }
    
    .navbar-badge {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.4rem 0.8rem;
        border-radius: 8px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    
    .category-badge {
        display: inline-block;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-left: 0.5rem;
    }
    </style>
    """, unsafe_allow_html=True
)

# ---------------- Settings ----------------
USE_LOCAL_GEMINI_TOOL = False
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEN_API_BASE = "https://generativelanguage.googleapis.com/v1/models"

if USE_LOCAL_GEMINI_TOOL:
    try:
        from src.tools.gemini_tool import ask_gemini as _ask_gemini
    except Exception as e:
        _ask_gemini = None

def generate_text_http(prompt: str, model: str = None, key: str = None, timeout: int = 30) -> str:
    """Simple Gemini HTTP call."""
    if not key:
        raise RuntimeError("GEMINI_API_KEY not found. Set GEMINI_API_KEY in environment.")
    model = model or GEMINI_MODEL
    url = f"{GEN_API_BASE}/{model}:generateContent?key={key}"
    payload = {"contents":[{"parts":[{"text": prompt}]}]}
    r = requests.post(url, json=payload, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"Gemini error {r.status_code}: {r.text}")
    j = r.json()
    try:
        return j["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return json.dumps(j, indent=2)

def generate_text(prompt: str):
    """Unified wrapper."""
    if USE_LOCAL_GEMINI_TOOL and '_ask_gemini' in globals() and _ask_gemini:
        return _ask_gemini(prompt)
    return generate_text_http(prompt, key=GEMINI_KEY)

# Dynamic section templates based on topic category
CATEGORY_SECTIONS = {
    "person": {
        "overview": ("📊", "Write a comprehensive 4-5 sentence overview about {topic}, including who they are and why they're notable."),
        "biography": ("👤", "Write a detailed biography covering early life, background, and personal history of {topic}."),
        "career": ("💼", "Describe the career journey, major roles, and professional milestones of {topic}."),
        "achievements": ("🏆", "List the major achievements, awards, and recognition earned by {topic}."),
        "impact": ("⭐", "Explain the impact, influence, and legacy of {topic} in their field."),
        "insights": ("💡", "Provide 7-10 interesting facts and key insights about {topic}.")
    },
    "technology": {
        "overview": ("📊", "Write a comprehensive 4-5 sentence overview explaining what {topic} is and its significance."),
        "fundamentals": ("🔬", "Explain the fundamental concepts, principles, and how {topic} works."),
        "applications": ("🚀", "Describe the real-world applications and use cases of {topic}."),
        "trends": ("📈", "Analyze current trends, developments, and the future outlook for {topic}."),
        "challenges": ("⚠️", "Discuss the main challenges, limitations, and concerns related to {topic}."),
        "insights": ("💡", "Provide 7-10 key facts and interesting insights about {topic}.")
    },
    "company": {
        "overview": ("📊", "Write a comprehensive 4-5 sentence overview about {topic}, including what they do and their market position."),
        "history": ("📚", "Describe the founding, growth history, and major milestones of {topic}."),
        "products": ("📦", "List and describe the main products, services, or offerings of {topic}."),
        "business": ("💼", "Analyze the business model, revenue streams, and market strategy of {topic}."),
        "impact": ("🌟", "Explain the market impact, industry influence, and significance of {topic}."),
        "insights": ("💡", "Provide 7-10 interesting facts and key insights about {topic}.")
    },
    "event": {
        "overview": ("📊", "Write a comprehensive 4-5 sentence overview of {topic}, covering what happened and its significance."),
        "timeline": ("⏱️", "Create a detailed timeline of key moments and phases of {topic}."),
        "key_figures": ("👥", "Identify and describe the important people and entities involved in {topic}."),
        "impact": ("💥", "Explain the immediate and long-term impact and consequences of {topic}."),
        "context": ("🌍", "Provide the historical, political, or social context surrounding {topic}."),
        "insights": ("💡", "Provide 7-10 important facts and insights about {topic}.")
    },
    "concept": {
        "overview": ("📊", "Write a comprehensive 4-5 sentence introduction explaining {topic}."),
        "explanation": ("📖", "Provide a detailed explanation of what {topic} means and its core ideas."),
        "history": ("📚", "Describe the origins, development, and evolution of {topic}."),
        "applications": ("🎯", "Explain how {topic} is applied or used in practice."),
        "significance": ("⭐", "Discuss why {topic} is important and its impact on society or the field."),
        "insights": ("💡", "Provide 7-10 key takeaways and interesting facts about {topic}.")
    },
    "general": {
        "overview": ("📊", "Write a comprehensive 4-5 sentence executive summary about {topic}."),
        "key_facts": ("📌", "List the most important facts and information about {topic}."),
        "background": ("📚", "Provide detailed background information and context about {topic}."),
        "analysis": ("🔍", "Provide an in-depth analysis and examination of {topic}."),
        "significance": ("⭐", "Explain the importance, relevance, and impact of {topic}."),
        "insights": ("💡", "Provide 7-10 actionable insights and key takeaways about {topic}.")
    }
}

@lru_cache(maxsize=100)
def classify_topic(topic: str) -> str:
    """Classify the topic into a category using AI."""
    classification_prompt = f"""Classify the following topic into ONE category: person, technology, company, event, or concept.

Topic: {topic}

Rules:
- person: individuals, celebrities, historical figures, leaders
- technology: software, hardware, scientific technologies, technical systems
- company: businesses, organizations, brands, corporations
- event: historical events, incidents, wars, competitions, ceremonies
- concept: ideas, theories, philosophical concepts, abstract topics

Reply with ONLY ONE WORD: person, technology, company, event, or concept"""
    
    try:
        result = generate_text(classification_prompt).strip().lower()
        # Extract first word if response is longer
        first_word = result.split()[0].strip('.,!?')
        if first_word in ['person', 'technology', 'company', 'event', 'concept']:
            return first_word
        return 'general'
    except Exception:
        return 'general'

def get_sections_for_topic(topic: str):
    """Get appropriate sections based on topic classification."""
    category = classify_topic(topic)
    return category, CATEGORY_SECTIONS.get(category, CATEGORY_SECTIONS['general'])

@lru_cache(maxsize=256)
def fetch_card_content(card_key: str, topic: str, prompt_template: str):
    prompt = prompt_template.format(topic=topic)
    return generate_text(prompt)

# ---------------- Session State ----------------
if "topic" not in st.session_state: st.session_state.topic = ""
if "ran" not in st.session_state: st.session_state.ran = False
if "selected" not in st.session_state: st.session_state.selected = "overview"
if "cache" not in st.session_state: st.session_state.cache = {}
if "research_count" not in st.session_state: st.session_state.research_count = 0
if "current_category" not in st.session_state: st.session_state.current_category = "general"
if "current_sections" not in st.session_state: st.session_state.current_sections = {}

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("<h2 style='margin-bottom: 1.5rem;'>🔬 Research Control</h2>", unsafe_allow_html=True)
    
    topic = st.text_input("🎯 Topic to Research", value=st.session_state.get("topic",""), placeholder="e.g., Elon Musk, AI, Tesla, World War II")
    run = st.button("🚀 Launch Research", key="run_btn")
    
    st.markdown("<div style='margin: 2rem 0 1rem 0; border-top: 1px solid #334155; padding-top: 1rem;'></div>", unsafe_allow_html=True)
    
    st.markdown("<h3 style='font-size: 1rem; margin-bottom: 1rem;'>⚙️ Advanced Options</h3>", unsafe_allow_html=True)
    show_raw = st.checkbox("Show raw JSON response", key="raw_json")
    
    st.markdown("<h3 style='font-size: 1rem; margin: 1.5rem 0 0.5rem 0;'>🤖 Model Settings</h3>", unsafe_allow_html=True)
    model_name = st.text_input("Model", value=GEMINI_MODEL, key="model_box", help="Gemini model to use for generation")
    
    st.markdown("<div style='margin: 2rem 0 1rem 0; border-top: 1px solid #334155; padding-top: 1rem;'></div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style='background: rgba(102, 126, 234, 0.1); padding: 1rem; border-radius: 8px; font-size: 0.85rem; line-height: 1.6;'>
    <strong>💡 Smart Sections:</strong><br>
    • ARENA auto-detects your topic type<br>
    • Sections adapt to the topic category<br>
    • Get relevant insights for any research<br>
    • Explore personalized content
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div style='margin-top: 2rem; padding: 1rem; background: rgba(255,255,255,0.05); border-radius: 8px; text-align: center;'>
    <div style='font-size: 0.75rem; opacity: 0.7; margin-bottom: 0.5rem;'>RESEARCH SESSIONS</div>
    <div style='font-size: 2rem; font-weight: 700;'>{st.session_state.research_count}</div>
    </div>
    """, unsafe_allow_html=True)

# Handle research button
if run:
    if not topic.strip():
        st.sidebar.warning("⚠️ Please enter a topic to research")
    else:
        st.session_state.topic = topic.strip()
        st.session_state.ran = True
        st.session_state.cache = {}
        st.session_state.research_count += 1
        
        # Classify topic and get appropriate sections
        with st.spinner("🧠 Analyzing topic..."):
            category, sections = get_sections_for_topic(st.session_state.topic)
            st.session_state.current_category = category
            st.session_state.current_sections = sections
            st.session_state.selected = list(sections.keys())[0]  # Select first section

# ---------------- Main Content ----------------
# Custom Navbar
st.markdown("""
<div class='custom-navbar'>
    <div class='navbar-brand'>🔬 ARENA</div>
    <div class='navbar-links'>
        <span class='navbar-link'>📊 Dashboard</span>
        <span class='navbar-link'>🔍 Research</span>
        <span class='navbar-link'>📚 History</span>
        <span class='navbar-badge'>v2.0</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div style='text-align: center; margin-bottom: 2rem;'>
    <div class='hero-title'>ARENA</div>
    <div class='hero-subtitle'>Advanced Research & Exploration Neural Assistant</div>
    <div class='creator-badge'>✨ Created by Gaurav</div>
</div>
""", unsafe_allow_html=True)

# Main layout
col1, col2 = st.columns([2, 1])

with col1:
    # Status indicator
    if not st.session_state.ran:
        st.markdown("""
        <div class='research-card'>
            <div class='card-title'>👋 Welcome to ARENA</div>
            <div class='card-description'>
                Your intelligent research companion powered by advanced AI. Enter any topic in the sidebar 
                and launch your research to unlock comprehensive insights with <strong>smart, adaptive sections</strong>.
                <br><br>
                <strong>✨ Smart Feature:</strong> ARENA automatically detects if your topic is a person, technology, 
                company, event, or concept and shows relevant sections!
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        category_emoji = {
            "person": "👤",
            "technology": "💻",
            "company": "🏢",
            "event": "📅",
            "concept": "💭",
            "general": "📖"
        }
        
        st.markdown(f"""
        <div class='research-card' style='background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);'>
            <div class='card-title'>
                ✅ Research Complete
                <span class='category-badge'>{category_emoji.get(st.session_state.current_category, '📖')} {st.session_state.current_category.upper()}</span>
            </div>
            <div class='card-description'>
                <strong>Topic:</strong> {st.session_state.topic}<br>
                <strong>Category:</strong> Auto-detected as {st.session_state.current_category}<br>
                <strong>Smart Sections:</strong> {len(st.session_state.current_sections)} customized sections loaded<br>
                <strong>Time:</strong> {datetime.now().strftime("%I:%M %p, %B %d, %Y")}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Section selector (only show if research has been run)
    if st.session_state.ran and st.session_state.current_sections:
        st.markdown("<div style='margin: 2rem 0 1rem 0;'><h3 style='font-size: 1.25rem; font-weight: 700; color: #1e293b;'>📑 Smart Research Sections</h3></div>", unsafe_allow_html=True)
        
        card_keys = list(st.session_state.current_sections.keys())
        
        # Create labels with icons
        section_labels = [f"{st.session_state.current_sections[key][0]} {key.replace('_', ' ').title()}" 
                         for key in card_keys]
        
        chosen_idx = st.radio(
            "",
            options=range(len(card_keys)),
            index=card_keys.index(st.session_state.selected) if st.session_state.selected in card_keys else 0,
            horizontal=True,
            format_func=lambda x: section_labels[x]
        )
        chosen = card_keys[chosen_idx]
        st.session_state.selected = chosen
        
        # Get icon and prompt for selected section
        icon, prompt_template = st.session_state.current_sections[chosen]
        
        # Content display card
        st.markdown(f"""
        <div class='research-card'>
            <div class='card-title'>
                <span class='icon'>{icon}</span>
                {chosen.replace('_', ' ').title()}
            </div>
            <div class='card-description'>
                Tailored for <strong>{st.session_state.current_category}</strong> topics • Researching: <strong>{st.session_state.topic}</strong>
            </div>
        """, unsafe_allow_html=True)
        
        try:
            with st.spinner("🤖 Generating comprehensive analysis..."):
                ck = (chosen, st.session_state.topic, prompt_template)
                if ck not in st.session_state.cache:
                    txt = fetch_card_content(chosen, st.session_state.topic, prompt_template)
                    st.session_state.cache[ck] = txt
                else:
                    txt = st.session_state.cache[ck]
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            txt = None
        
        if txt:
            st.markdown(f"<div class='result-content'>{txt}</div>", unsafe_allow_html=True)
            
            if show_raw:
                st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
                with st.expander("🔍 View Raw JSON Response"):
                    st.code(json.dumps({"result": txt, "category": st.session_state.current_category}, indent=2), language="json")
        
        st.markdown("</div>", unsafe_allow_html=True)
    elif not st.session_state.ran:
        st.markdown("<div class='research-card'><div class='result-content' style='text-align: center; color: #64748b;'>🔍 Run a research to see smart sections appear here</div></div>", unsafe_allow_html=True)

with col2:
    # Research metrics
    st.markdown(f"""
    <div class='meta-box'>
        <div class='meta-title'>📈 Research Metrics</div>
        <div class='meta-item'>
            <div class='meta-label'>Current Topic</div>
            <div class='meta-value'>{st.session_state.topic or '—'}</div>
        </div>
        <div class='meta-item'>
            <div class='meta-label'>Topic Category</div>
            <div class='meta-value'>{st.session_state.current_category.upper()}</div>
        </div>
        <div class='meta-item'>
            <div class='meta-label'>Active Section</div>
            <div class='meta-value'>{st.session_state.current_sections.get(st.session_state.selected, ['📄'])[0]} {st.session_state.selected.replace('_', ' ').title()}</div>
        </div>
        <div class='meta-item'>
            <div class='meta-label'>Cached Results</div>
            <div class='meta-value'>{len(st.session_state.cache)} sections</div>
        </div>
        <div class='meta-item'>
            <div class='meta-label'>Model</div>
            <div class='meta-value'>{GEMINI_MODEL}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick actions
    st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div class='meta-box'>
        <div class='meta-title'>⚡ Quick Actions</div>
    """, unsafe_allow_html=True)
    
    if st.button("🗑️ Clear All Cache"):
        st.session_state.cache = {}
        st.success("✅ Cache cleared!")
    
    if st.button("🔄 Refresh Current"):
        # Remove current from cache
        keys_to_remove = [k for k in st.session_state.cache.keys() if k[0] == st.session_state.selected and k[1] == st.session_state.topic]
        for k in keys_to_remove:
            st.session_state.cache.pop(k, None)
        st.rerun()
    
    if st.button("🆕 New Research"):
        st.session_state.ran = False
        st.session_state.cache = {}
        st.session_state.topic = ""
        st.session_state.current_category = "general"
        st.session_state.current_sections = {}
        st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Info box
    st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class='meta-box' style='background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);'>
        <div style='font-size: 0.9rem; line-height: 1.6; color: #475569;'>
            <strong>🎯 Smart Adaptive Sections</strong><br><br>
            ARENA automatically detects your topic type and provides relevant sections:<br><br>
            <strong>👤 Person:</strong> Bio, Career, Achievements<br>
            <strong>💻 Technology:</strong> Fundamentals, Applications<br>
            <strong>🏢 Company:</strong> History, Products, Business<br>
            <strong>📅 Event:</strong> Timeline, Impact, Context<br>
            <strong>💭 Concept:</strong> Explanation, Significance
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("""
<div class='footer'>
    <strong>ARENA</strong> - Advanced Research & Exploration Neural Assistant<br>
    Powered by Gemini AI • Created with ❤️ by <strong>Gaurav</strong><br>
    <span style='opacity: 0.6;'>© 2024 • Building the future of AI research with Smart Adaptive Sections</span>
</div>
""", unsafe_allow_html=True)