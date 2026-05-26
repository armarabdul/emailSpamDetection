# Email Spam Detection with Streamlit

A machine learning-powered web application to detect spam emails and SMS messages using multiple classification models.

## 📋 Requirements

- Python 3.8 or higher
- All trained model files (RFC.pkl, DTC.pkl, MNB.pkl, vectorizer.pkl, stemmer.pkl)

## 🚀 Setup Instructions

### Step 1: Install Dependencies
Open PowerShell/Command Prompt and run:

```bash
pip install -r requirements.txt
```

### Step 2: Generate Model Files
Before running the Streamlit app, you need to:

1. Run all cells in the Jupyter notebook (`EMAIL_SPAM_DETECTION.ipynb`) to train and save the models
2. This will create these files in the same directory:
   - `RFC.pkl` - Random Forest Classifier
   - `DTC.pkl` - Decision Tree Classifier
   - `MNB.pkl` - Multinomial Naïve Bayes
   - `vectorizer.pkl` - CountVectorizer for text transformation
   - `stemmer.pkl` - PorterStemmer for text preprocessing

### Step 3: Run the Streamlit App

```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`

## 💻 How to Use

1. **Input Text**: Paste your email or SMS message in the text area
2. **Select Models**: Choose which models to use from the sidebar (default: RFC + MNB)
3. **Click "Check Spam"**: The app will analyze the text using selected models
4. **View Results**: 
   - See individual predictions from each model
   - Check confidence scores
   - View consensus prediction

## 📊 Features

- **Multiple Models**: Compare results from 3 different ML models
- **Confidence Scores**: See prediction probability for each model
- **Consensus Decision**: Get an overall spam/not spam decision
- **Spam Keyword Highlighting**: Detect and highlight suspicious spam trigger words in the input text
- **Text Preprocessing**: Automatic text cleaning, stemming, and vectorization
- **User-Friendly Interface**: Clean, intuitive Streamlit dashboard

## 🎯 Model Performance

- **Random Forest Classifier (RFC)**: Excellent accuracy with feature importance
- **Decision Tree Classifier (DTC)**: Fast and interpretable predictions
- **Multinomial Naïve Bayes (MNB)**: Optimized for text classification

## 📁 File Structure

```
Email Spam Detection Project/
├── EMAIL_SPAM_DETECTION.ipynb  # Training notebook
├── app.py                       # Streamlit application
├── requirements.txt             # Python dependencies
├── RFC.pkl                      # Random Forest model
├── DTC.pkl                      # Decision Tree model
├── MNB.pkl                      # Naïve Bayes model
├── vectorizer.pkl               # Text vectorizer
└── stemmer.pkl                  # Text stemmer
```

## 🔧 Troubleshooting

**Models not found error:**
- Make sure you've run the entire Jupyter notebook first
- Verify all .pkl files are in the same directory as app.py

**NLTK stopwords error:**
- The app will automatically download stopwords on first run
- If this fails, manually run: `nltk.download('stopwords')`

## 📝 Example Usage

Input: "Win free money now! Click here to claim your prize"
Expected Output: **SPAM DETECTED** ✓

Input: "Hello, can you confirm the meeting at 3 PM?"
Expected Output: **NOT SPAM** ✓

---

Built with ❤️ using Streamlit and Machine Learning
