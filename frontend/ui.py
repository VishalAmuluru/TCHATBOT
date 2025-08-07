import streamlit as st
import requests

# -- PAGE CONFIGURATION --
st.set_page_config(
    page_title="Tariff Management System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -- GLOBAL DARK THEME STYLES --
st.markdown("""
<style>
body, .main {
    background: #191a24 !important;
    color: #f2f4fc !important;
    font-family: 'Segoe UI', 'Roboto', 'Arial', sans-serif;
}
.st-emotion-cache-1d391kg, .css-1d391kg {
    background: #232653 !important;
    color: #e0e7ff !important;
    border-right: 1px solid #524fe5 !important;
}
.sidebar-title {
    color: #f9f9ff !important;
    font-size: 1.5rem;
    font-weight: 700;
    text-align: center;
    letter-spacing: 1px;
    margin: 1.3rem 0 0.6rem 0;
}
.sidebar-mark {
    color: #cecafe !important;
    font-size: 1.1rem;
    text-align:center;
}
.capability-item {
    background: #292c48;
    color: #e0e7ff !important;
    border-radius: 8px;
    margin: .65em 0;
    padding: .65em 1em;
    border-left: 4px solid #7c6bed;
}
.capability-item strong {color: #fff !important;}
.capability-item small {color: #bdb7fd !important;}
#MainMenu, .stDeployButton, footer, .stApp > header {display: none !important; visibility: hidden;}
.header-section {
    background: linear-gradient(110deg, #313874 0%, #7a5aea 100%);
    color: #fff;
    margin: 2rem 0 1.8rem 0;
    border-radius: 15px;
    padding: 2.2rem 0 2rem 0;
    box-shadow: 0 8px 32px 0 #2d259b36;
    text-align: center;
}
.header-title {
    font-size: 2.4rem; font-weight: 800; margin-bottom: 0.15rem; color: #fff !important;
}
.header-subtitle {
    font-size: 1.1rem; opacity: .96; color: #dadcff !important; margin-bottom: 0;
}
.search-area {
    background: #252855 !important;
    color: #e8eafd !important;
    padding: 2.5rem 2rem 2rem 2rem;
    border-radius: 13px;
    border: 1.1px solid #3b378c;
    margin-bottom: 2.2rem;
    box-shadow: 0 2px 12px rgba(62,47,201,0.12);
    max-width: 900px;
    margin-left:auto; margin-right:auto;
}
.search-area h2 {color: #bcbff8 !important;}
.search-area p {color: #a4aafa !important;}
.stTextInput > div > div > input,
.stSelectbox > div > div > div,
.stTextInput input, .stSelectbox select {
    background: #181927 !important;
    color: #f3f5fa !important;
    border: 1.8px solid #5b5eac !important;
    border-radius: 6px !important;
    font-size: 1.07rem;
}
.stTextInput input:focus, .stSelectbox > div > div > div:focus { border-color: #9475fc !important; }
.stTextInput label, .stSelectbox label {
    color: #cbcaf7 !important; font-weight: 500; font-size: 1rem;
}
.stButton > button {
    background: linear-gradient(111deg, #6e6df0, #b282fa) !important;
    color: #fff !important;
    border: none;
    border-radius: 6px !important;
    padding: .8rem 2rem;
    font-weight: 700;
    width: 100%;
    font-size: 1.07rem;
    transition: all .17s;
}
.stButton > button:hover {
    background: #232653 !important;
    color: #a09ffc !important;
    box-shadow: 0 4px 18px #8271e561;
}
.metric-area { margin: 2rem 0 .5rem 0; }
.stMetric, .metric-inner {
    background: #252855 !important;
    padding: 1.1rem 1.25rem;
    border-radius: 8px;
    border: 1.2px solid #484aa7;
    box-shadow: 0 1px 6px rgba(75,75,140, 0.06);
    margin-bottom: 1rem;
    color: #f4f6fc !important;
}
.stMetric label, .metric-label { color: #9ea7fa !important; font-size: 1.03rem;}
.stMetric div[data-testid="metric-value"] {
    color: #e6eafe !important;
    font-weight: 700 !important;
    font-size: 1.3rem !important;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR
with st.sidebar:
    st.markdown('<div class="sidebar-title">MOURI TECH</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-mark"><b>Tariff Management System</b><br>Professional tariff analysis platform</div>', unsafe_allow_html=True)
    st.markdown("___")
    st.markdown("""
    <div class="capability-item"><strong>Tariff Calculation</strong><br>
        <small>Cost analysis and optimization</small></div>
    <div class="capability-item"><strong>Country Comparison</strong><br>
        <small>Alternative sourcing analysis</small></div>
    <div class="capability-item"><strong>Material Options</strong><br>
        <small>Material cost optimization</small></div>
    <div class="capability-item"><strong>Export Reports</strong><br>
        <small>Professional documentation</small>
    </div>
    """, unsafe_allow_html=True)

# HEADER
st.markdown("""
<div class="header-section">
    <div class="header-title">Tariff Management System</div>
    <div class="header-subtitle">
        AI-powered platform for tariff analysis and international trade optimization.
    </div>
</div>
""", unsafe_allow_html=True)

# SESSION STATE INIT
init_state = {
    "chat_history": [],
    "last_result": None,
    "selected_feature": None,
    "feature_context": None,
    "bot_chat_history": [],
}
for k, v in init_state.items():
    if k not in st.session_state:
        st.session_state[k] = v

# SEARCH SECTION
st.markdown('<div class="search-area">', unsafe_allow_html=True)
st.markdown("## Search Products & HTS Codes")
st.markdown("Type product name or code (e.g., <i>steel rods, 4901.10.10, rice</i>) to analyze tariffs and get trade details.", unsafe_allow_html=True)
with st.form("search_form", clear_on_submit=True):
    col1, col2 = st.columns([5, 1])
    with col1:
        search_input = st.text_input("Search", placeholder="e.g., steel pipes, 6203.42.05, electronics", label_visibility="collapsed")
    with col2:
        search_btn = st.form_submit_button("🔍 Search")
st.markdown('</div>', unsafe_allow_html=True)

# HANDLE SEARCH
if search_btn and search_input.strip():
    st.session_state["chat_history"].append({"role": "user", "content": search_input})
    with st.spinner("Searching tariff intelligence..."):
        try:
            response = requests.post(
                "http://localhost:8000/chat",
                json={"question": search_input, "history": st.session_state["chat_history"]},
                timeout=30
            )
            data = response.json()
            reply = data["response"]
            result = data["result"]
            st.session_state["chat_history"].append({"role": "bot", "content": reply})

            if "What would you like to do next?" in reply:
                reply = reply.split("What would you like to do next?")[0]
            st.info(reply)

            if result:
                st.session_state["last_result"] = result
                st.session_state["selected_feature"] = None
                st.session_state["feature_context"] = None
                st.session_state["bot_chat_history"] = []
        except Exception:
            st.error("Search failed, please check your connection and try again 🎯.")

# PRODUCT INFO & FEATURES
if st.session_state["last_result"]:
    product = st.session_state["last_result"]
    st.markdown("#### Product Information")
    with st.container():
        c1, c2, c3 = st.columns(3)
        c1.metric("HTS Code", product.get('HTS_Code', 'N/A'))
        c1.metric("General Duty", product.get('General_Duty_Rate', 'N/A'))
        c2.metric("Country of Origin", product.get('Country_of_Origin', 'N/A'))
        c2.metric("FTA Rate", product.get('Special_Duty_Rate', 'N/A'))
        c3.metric("Primary Material", product.get('Product_Material', 'N/A'))
        c3.metric("Landed Cost", f"${product.get('Estimated_Landed_Cost', 'N/A')}")

    st.markdown("#### Analysis Options")
    st.markdown("Select an analysis to run for your result below ⤵️")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💰 Tariff Calculation", use_container_width=True):
            st.session_state["selected_feature"] = "Tariff Impact Calculation"
        if st.button("🔬 Material Analysis", use_container_width=True):
            st.session_state["selected_feature"] = "Material Optimization"
    with col2:
        if st.button("🌍 Country Comparison", use_container_width=True):
            st.session_state["selected_feature"] = "International Tariff Simulation"
        if st.button("📊 Export Report", use_container_width=True):
            st.session_state["selected_feature"] = "Custom Report Download"

    # -- Feature UI and Action --
    if st.session_state["selected_feature"]:
        st.markdown(f"##### {st.session_state['selected_feature']} Options")
        extra_params = {}
        if st.session_state["selected_feature"] == "International Tariff Simulation":
            try:
                from app.whatif_simulation import get_available_countries_for_product
                from app.data_utils import load_trade_data
                df = load_trade_data()
                available = get_available_countries_for_product(product.get('Description', ''), df)
                current_country = product.get('Country_of_Origin', '')
                available = [c for c in available if c != current_country]
                if available:
                    st.info(f"Current source: **{current_country}**")
                    country_choice = st.selectbox("Select country for comparison:", ["Select country..."] + available)
                    if country_choice != "Select country...":
                        st.success(f"Comparing with: **{country_choice}**")
                        extra_params = {"country": country_choice}
                    else:
                        st.warning("Please select a country")
                else:
                    st.warning("No alternative countries available for this product.")
            except ImportError:
                country_input = st.text_input("Country name:")
                if country_input:
                    extra_params = {"country": country_input}
        if st.button("🏁 Run Analysis", type="primary", use_container_width=True):
            if st.session_state["selected_feature"] == "International Tariff Simulation" and not extra_params:
                st.error("Please select a country for comparison first.")
            else:
                with st.spinner("Running analysis..."):
                    try:
                        response = requests.post(
                            "http://localhost:8000/feature",
                            json={
                                "feature": st.session_state["selected_feature"],
                                "context": st.session_state["last_result"],
                                "history": st.session_state["chat_history"],
                                "extra": extra_params
                            },
                            timeout=30
                        )
                        ans = response.json()["response"]
                        st.session_state["chat_history"].append({"role": "bot", "content": ans})
                        st.success("Analysis complete!")
                        st.markdown(ans)
                        # ==== Only reset the context/history if this is a NEW analysis
                        st.session_state["feature_context"] = ans
                        st.session_state["bot_chat_history"] = []
                    except Exception:
                        st.error("Analysis failed. Please try again in a moment 📉.")

# === ALWAYS RENDER THE CHATBOT PANEL IF FEATURE CONTEXT EXISTS ===
if st.session_state["feature_context"] and st.session_state["selected_feature"]:
    st.markdown("---")
    st.markdown("<div style='color:#b3a2ff;font-size:1.1rem'><b>🤖 Ask the Assistant about this Analysis:</b></div>", unsafe_allow_html=True)
    st.markdown("<div style='color:#9e9cd6'>Ask detailed questions about tariff logic, trade scenarios, or clarify any info above.</div>", unsafe_allow_html=True)
    for ch in st.session_state["bot_chat_history"]:
        if ch["role"] == "user":
            st.markdown(
                f"<div style='background:#181927;padding:0.5rem 0.9rem;margin-bottom:0.3em;border-radius:6px;color:#b9d8ff'><b>You:</b> {ch['content']}</div>",
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"<div style='background:#21246a;padding:0.6rem 0.9rem;margin-bottom:.4em;border-radius:6px;color:#b0ffcc'><b>Bot:</b> {ch['content']}</div>",
                unsafe_allow_html=True
            )
    chat_cols = st.columns([8,1])
    with chat_cols[0]:
        chat_question = st.text_input(
            "Chat with the assistant",
            key=f"chatbot_input_{st.session_state['selected_feature']}",
            placeholder="Type your follow-up question here …",
            label_visibility="collapsed"
        )
    with chat_cols[1]:
        chat_send = st.button("Send", key=f"chatbot_send_{st.session_state['selected_feature']}", use_container_width=True)
    if chat_send and chat_question.strip():
        st.session_state["bot_chat_history"].append({"role": "user", "content": chat_question})
        chatbot_payload = {
            "feature_context": st.session_state["feature_context"],
            "chat_history": st.session_state["bot_chat_history"],
        }
        with st.spinner("Bot is typing..."):
            try:
                r = requests.post(
                    "http://localhost:8000/chatbot",
                    json=chatbot_payload,
                    timeout=30
                )
                reply = r.json().get("response", "No response from bot.")
            except Exception as e:
                reply = f"Error: {e}"
        st.session_state["bot_chat_history"].append({"role": "bot", "content": reply})
        st.rerun()   # <--- The ONLY correct way for Streamlit 1.27+!

# SIMPLE CHAT HISTORY
if st.session_state["chat_history"]:
    with st.expander("💬 Chat History", expanded=False):
        for msg in st.session_state["chat_history"]:
            role = "You" if msg["role"] == "user" else "System"
            st.markdown(f"**{role}:** {msg['content']}")
