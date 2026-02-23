from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from authlib.integrations.flask_client import OAuth
import joblib
import re
import csv
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Google OAuth Configuration
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.environ.get('GOOGLE_CLIENT_ID'),
    client_secret=os.environ.get('GOOGLE_CLIENT_SECRET'),
    access_token_url='https://accounts.google.com/o/oauth2/token',
    access_token_params=None,
    authorize_url='https://accounts.google.com/o/oauth2/auth',
    authorize_params=None,
    api_base_url='https://www.googleapis.com/oauth2/v1/',
    userinfo_endpoint='https://www.googleapis.com/oauth2/v1/userinfo',
    client_kwargs={'scope': 'openid email profile'},
    jwks_uri='https://www.googleapis.com/oauth2/v3/certs'
)

# Load ML model and vectorizer
model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

# Phishing domains for URL reputation (fallback set)
PHISHING_DOMAINS = set()
try:
    with open('phishing_domains.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            PHISHING_DOMAINS.add(row[0].strip().lower())
except FileNotFoundError:
    PHISHING_DOMAINS = {
        'fake-bank.com', 'pc-security-scan.com', 'win-gift.com',
        'secure-bank-verify.com', 'claims@prize-winners.net',
        'amzn-security.com', 'facebook-security.com'
    }

# --- Helper functions (same as before) ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def extract_urls(text):
    url_pattern = re.compile(r'https?://[^\s]+|www\.[^\s]+')
    return url_pattern.findall(text)

def check_urls(urls):
    malicious = []
    for url in urls:
        domain = re.sub(r'^https?://(www\.)?', '', url).split('/')[0].lower()
        if domain in PHISHING_DOMAINS:
            malicious.append(url)
    return malicious

def get_suspicious_words(text, model, vectorizer, top_n=5):
    feature_names = vectorizer.get_feature_names_out()
    vec = vectorizer.transform([text])
    non_zero = vec.nonzero()[1]
    if len(non_zero) == 0:
        return []
    importances = model.feature_importances_
    scores = []
    for idx in non_zero:
        tfidf_val = vec[0, idx]
        importance = importances[idx]
        scores.append((feature_names[idx], tfidf_val * importance))
    scores.sort(key=lambda x: x[1], reverse=True)
    return [word for word, _ in scores[:top_n]]

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# --- Routes ---
@app.route('/')
@login_required
def home():
    return render_template('index.html', email=session.get('email'))

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/login/google')
def google_login():
    redirect_uri = url_for('authorize', _external=True)
    print(f"DEBUG: redirect_uri = {redirect_uri}")
    return google.authorize_redirect(redirect_uri)

@app.route('/login/google/authorized')
def authorize():
    token = google.authorize_access_token()
    userinfo = google.get('userinfo').json()
    email = userinfo.get('email')
    if email:
        session['email'] = email
        session['name'] = userinfo.get('name', '')
        return redirect(url_for('home'))
    return "Authentication failed", 400

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    data = request.get_json()
    email_text = data.get('text', '')

    if not email_text.strip():
        return jsonify({'error': 'No text provided'}), 400

    cleaned = clean_text(email_text)
    vec = vectorizer.transform([cleaned])
    proba = model.predict_proba(vec)[0]
    pred_class = model.predict(vec)[0]
    confidence = proba[pred_class]

    response = {
        'prediction': int(pred_class),
        'label': 'Phishing' if pred_class == 1 else 'Legitimate',
        'confidence': float(confidence),
        'prob_legit': float(proba[0]),
        'prob_phish': float(proba[1])
    }

    suspicious_words = get_suspicious_words(cleaned, model, vectorizer)
    response['suspicious_words'] = suspicious_words

    urls = extract_urls(email_text)
    malicious_urls = check_urls(urls)
    response['malicious_urls'] = malicious_urls

    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True)