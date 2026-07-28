import streamlit as st
import time
from models import ModelManager
from preprocessing import clean_text
from spam_engine import SpamEngine
from prediction import Predictor
from utils import validate_input
from exceptions import SpamDetectorError
from logger import app_logger

# Set page configuration
st.set_page_config(
    page_title="Advanced Spam Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .reportview-container {
        background: #f0f2f6;
    }
    .metric-container {
        background-color: white;
        border-radius: 8px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
    }
    .stButton>button {
        background-color: #4b6bfb;
        color: white;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #3a54d6;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .spam-badge {
        background-color: #ff4b4b;
        color: white;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
    }
    .ham-badge {
        background-color: #00cc66;
        color: white;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_application_resources():
    """Loads models and components only once."""
    app_logger.info("Initializing Application Resources...")
    manager = ModelManager()
    return manager

# Load models
model_manager = load_application_resources()
predictor = Predictor(model_manager)
spam_engine = SpamEngine()

# --- Sidebar ---
st.sidebar.title("🛡️ System Status")

if model_manager.is_ready():
    st.sidebar.success("✅ System Online")
    st.sidebar.markdown("### Active Models:")
    for model_name in model_manager.get_available_models():
        st.sidebar.markdown(f"- 🟢 {model_name}")
else:
    st.sidebar.error("❌ System Offline")
    st.sidebar.warning("Required models failed to load. Please check the logs.")

st.sidebar.markdown("---")
st.sidebar.markdown("""
**About:**
This is an advanced spam detection engine utilizing:
- Heuristic Analysis
- Random Forest
- Decision Tree
- Multinomial Naive Bayes
- Weighted Ensemble Voting
""")

# --- Main Content ---
st.title("Advanced Email & SMS Spam Detector")
st.markdown("Analyze your messages securely and instantly.")

if not model_manager.is_ready():
    st.error("Cannot proceed. Critical models are missing. Ensure all .pkl files are present in the project directory.")
    st.stop()

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Message Analysis")
    user_input = st.text_area(
        "Paste the content you want to check:",
        height=200,
        placeholder="e.g., URGENT: Your account has been suspended! Click here to verify your identity..."
    )
    
    analyze_btn = st.button("🔍 Analyze Message", use_container_width=True)

with col2:
    st.subheader("Quick Tips")
    st.info("""
    - Do not click links in suspicious emails.
    - Check the sender's actual email address.
    - Banks will never ask for your password via email.
    - If it sounds too good to be true, it probably is.
    """)

# --- Analysis Logic ---
if analyze_btn:
    try:
        # 1. Validation
        validate_input(user_input)
        
        with st.spinner("Analyzing message with AI ensemble..."):
            time.sleep(0.5) # Simulate processing for better UX
            
            # 2. Heuristic Analysis
            heuristic_findings = spam_engine.analyze_text(user_input)
            
            # 3. Preprocessing
            processed_text = clean_text(user_input, model_manager.stemmer)
            
            # 4. ML Prediction
            result = predictor.predict(user_input, processed_text, heuristic_findings)
            
            if not result:
                st.error("Prediction failed. ML models might be unavailable.")
                st.stop()
                
            # --- Display Results ---
            st.markdown("---")
            st.header("📊 Analysis Report")
            
            res_col1, res_col2 = st.columns([1, 2])
            
            with res_col1:
                st.markdown("<div class='metric-container'>", unsafe_allow_html=True)
                st.subheader("Final Verdict")
                
                if result["is_spam"]:
                    st.markdown(f"<h1 style='color: #ff4b4b;'>SPAM</h1>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<h1 style='color: #00cc66;'>SAFE</h1>", unsafe_allow_html=True)
                    
                confidence = result["confidence_level"]
                prob_pct = result["final_spam_probability"] * 100
                
                st.metric("Spam Probability", f"{prob_pct:.1f}%")
                st.markdown(f"**Confidence:** {confidence}")
                st.markdown("</div>", unsafe_allow_html=True)
                
            with res_col2:
                st.subheader("🧠 Explainable AI Insights")
                
                if result["explainability"]:
                    for reason in result["explainability"]:
                        st.markdown(f"- {reason}")
                else:
                    st.markdown("- No specific insights available.")
                    
                # Show highlighted text
                st.markdown("#### Highlighted Triggers")
                highlighted_html = spam_engine.get_highlighted_html(user_input, heuristic_findings)
                st.markdown(highlighted_html, unsafe_allow_html=True)
                
            # Model Breakdown Expansion
            with st.expander("Show ML Model Breakdown"):
                mdl_cols = st.columns(len(result["model_details"]))
                for i, (m_name, details) in enumerate(result["model_details"].items()):
                    with mdl_cols[i]:
                        st.markdown(f"**{m_name}**")
                        lbl = "SPAM" if details['prediction'] == 1 else "SAFE"
                        st.write(f"Vote: {lbl}")
                        st.write(f"Spam Prob: {details['probability_spam']*100:.1f}%")
                        
            app_logger.info("Successfully completed message analysis.")
            
    except SpamDetectorError as e:
        app_logger.warning(f"Analysis stopped due to expected error: {e}")
        st.warning(str(e))
    except Exception as e:
        app_logger.error(f"Unexpected error during analysis: {e}")
        st.error("An unexpected error occurred during analysis. Please check the logs.")