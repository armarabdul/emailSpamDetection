import streamlit as st
import pickle
import re
from nltk.corpus import stopwords
import nltk

# Download stopwords if not already present
try:
    stopwords.words('english')
except:
    nltk.download('stopwords')

# Set page configs
st.set_page_config(
    page_title="Email Spam Detector",
    page_icon="📧",
    layout="wide"
)

# Load models and preprocessing tools
@st.cache_resource
def load_models():
    try:
        model1 = pickle.load(open("RFC.pkl", 'rb'))
        model2 = pickle.load(open("DTC.pkl", 'rb'))
        model3 = pickle.load(open("MNB.pkl", 'rb'))
        vectorizer = pickle.load(open("vectorizer.pkl", 'rb'))
        stemmer = pickle.load(open("stemmer.pkl", 'rb'))
        return model1, model2, model3, vectorizer, stemmer
    except FileNotFoundError as e:
        st.error(f"Error loading model files: {e}")
        return None, None, None, None, None

# Preprocess text
def preprocess_text(text, stemmer):
    review = re.sub('[^a-zA-Z]', ' ', text)
    review = review.lower()
    review = review.split()
    review = [stemmer.stem(word) for word in review if word not in stopwords.words('english')]
    return ' '.join(review)

SPAM_KEYWORDS = [
    "free", "win", "winner", "prize", "cash", "urgent", "offer", "buy",
    "purchase", "click", "claim", "limited", "discount", "congratulations",
    "credit", "loan", "guarantee", "risk-free", "now", "confirm", "verify"
]

def highlight_spam_text(text):
    pattern = re.compile(r'\b(' + '|'.join(re.escape(word) for word in SPAM_KEYWORDS) + r')\b', re.IGNORECASE)
    
    # Split text into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    highlighted_html_parts = []
    
    for sentence in sentences:
        if pattern.search(sentence):
            # Highlight keywords within spam sentences
            highlighted_sentence = pattern.sub(
                lambda m: f"<span style='background-color: #ff6b6b; color: white; font-weight: bold; padding: 2px 4px; border-radius: 3px;'>{m.group(0)}</span>",
                sentence
            )
            highlighted_html_parts.append(
                f"<div style='background-color: #ffe5e5; border-left: 4px solid #ff6b6b; padding: 8px; margin: 5px 0; border-radius: 4px;'>{highlighted_sentence}</div>"
            )
        else:
            highlighted_html_parts.append(f"<div style='padding: 5px 0;'>{sentence}</div>")
    
    highlighted_html = f"<div style='white-space: pre-wrap; padding: 12px; border-radius: 8px; background-color: #f9f9f9; border: 1px solid #e0e0e0;'>{''.join(highlighted_html_parts)}</div>"
    found_keywords = sorted({match.lower() for match in pattern.findall(text)})
    return highlighted_html, found_keywords

# Main app
st.title("📧 Email Spam Detection System")
st.markdown("---")

# Load models
model1, model2, model3, vectorizer, stemmer = load_models()

if model1 is None:
    st.error("Failed to load models. Please ensure all pickle files are in the same directory.")
else:
    # Sidebar for model selection
    st.sidebar.header("⚙️ Settings")
    models_to_use = st.sidebar.multiselect(
        "Select Models to Use:",
        ["Random Forest Classifier", "Decision Tree Classifier", "Multinomial Naïve Bayes"],
        default=["Random Forest Classifier", "Multinomial Naïve Bayes"]
    )
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("Input Email/SMS")
        user_input = st.text_area(
            "Enter email or SMS text to check:",
            height=150,
            placeholder="Paste your email or SMS message here..."
        )

        if user_input:
            highlighted_input, found_keywords = highlight_spam_text(user_input)
            st.markdown("### 🔎 Highlighted Spam Signal Words")
            st.markdown(highlighted_input, unsafe_allow_html=True)
            if found_keywords:
                st.info("Detected suspicious terms: " + ", ".join(found_keywords))
            else:
                st.success("No common spam trigger words detected.")
    
    with col2:
        st.header("Results")
        submit_btn = st.button("🔍 Check Spam", use_container_width=True)
    
    st.markdown("---")
    
    if submit_btn and user_input:
        # Preprocess input
        processed_text = preprocess_text(user_input, stemmer)
        
        # Vectorize input
        input_vector = vectorizer.transform([processed_text]).toarray()
        
        # Make predictions
        predictions = {}
        if "Random Forest Classifier" in models_to_use:
            pred_rfc = model1.predict(input_vector)[0]
            conf_rfc = model1.predict_proba(input_vector)[0]
            predictions["RFC"] = (pred_rfc, conf_rfc)
        
        if "Decision Tree Classifier" in models_to_use:
            pred_dtc = model2.predict(input_vector)[0]
            conf_dtc = model2.predict_proba(input_vector)[0]
            predictions["DTC"] = (pred_dtc, conf_dtc)
        
        if "Multinomial Naïve Bayes" in models_to_use:
            pred_mnb = model3.predict(input_vector)[0]
            conf_mnb = model3.predict_proba(input_vector)[0]
            predictions["MNB"] = (pred_mnb, conf_mnb)
        
        # Display results
        st.subheader("📊 Prediction Results")
        
        result_cols = st.columns(len(predictions))
        
        for idx, (model_name, (pred, confidence)) in enumerate(predictions.items()):
            with result_cols[idx]:
                if pred == 1:
                    st.error("🚨 SPAM DETECTED")
                    label = "SPAM"
                    color = "red"
                else:
                    st.success("✅ NOT SPAM")
                    label = "NOT SPAM"
                    color = "green"
                
                st.metric(
                    label=f"{model_name}",
                    value=label,
                    delta=f"Confidence: {max(confidence)*100:.2f}%"
                )
        
        # Summary
        st.markdown("---")
        st.subheader("📋 Detailed Analysis")
        
        # Calculate consensus
        spam_votes = sum(1 for _, (pred, _) in predictions.items() if pred == 1)
        total_votes = len(predictions)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Spam Votes", f"{spam_votes}/{total_votes}")
        
        with col2:
            consensus = "SPAM" if spam_votes > total_votes / 2 else "NOT SPAM"
            st.metric("Consensus", consensus)
        
        with col3:
            confidence_pct = (max(spam_votes, total_votes - spam_votes) / total_votes) * 100
            st.metric("Overall Confidence", f"{confidence_pct:.1f}%")
        
        # Show detailed confidence breakdown
        st.write("**Confidence Breakdown:**")
        detail_cols = st.columns(len(predictions))
        
        model_labels = {
            "RFC": "Random Forest",
            "DTC": "Decision Tree",
            "MNB": "Multinomial NB"
        }
        
        for idx, (model_key, (pred, confidence)) in enumerate(predictions.items()):
            with detail_cols[idx]:
                st.write(f"**{model_labels[model_key]}**")
                st.write(f"- Not Spam: {confidence[0]*100:.2f}%")
                st.write(f"- Spam: {confidence[1]*100:.2f}%")
    
    elif submit_btn and not user_input:
        st.warning("Please enter some text to check!")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>Spam Detection System | Machine Learning Model</p>
        <p style='font-size: 12px; color: gray;'>
            Models: Random Forest | Decision Tree | Multinomial Naïve Bayes
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
