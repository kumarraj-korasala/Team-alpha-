# PhishGuard AI 🛡️

**AI-Powered Phishing Detection Platform with Google Authentication**

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-311/)
[![Flask](https://img.shields.io/badge/flask-2.3.3-lightgrey)](https://flask.palletsprojects.com/)
[![XGBoost](https://img.shields.io/badge/XGBoost-2.0.3-orange)](https://xgboost.readthedocs.io/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3.2-green)](https://scikit-learn.org/)
[![Authlib](https://img.shields.io/badge/authlib-1.3.0-purple)](https://authlib.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.0-38bdf8)](https://tailwindcss.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Abstract](#abstract)
- [Introduction](#introduction)
- [Problem Statement](#problem-statement)
- [Dataset](#dataset)
  - [Data Sources](#data-sources)
  - [Data Combination](#data-combination)
- [Methodology](#methodology)
  - [Data Preprocessing](#data-preprocessing)
  - [Feature Extraction](#feature-extraction)
  - [Model Selection](#model-selection)
  - [Training](#training)
- [Model Performance](#model-performance)
- [Features](#features)
  - [Core Prediction](#core-prediction)
  - [Suspicious Word Highlighting](#suspicious-word-highlighting)
  - [URL Reputation Check](#url-reputation-check)
  - [AI Agent (Chatbot)](#ai-agent-chatbot)
  - [Threat Meter](#threat-meter)
  - [Scan History](#scan-history)
  - [Mini Stats](#mini-stats)
  - [Dark Mode](#dark-mode)
  - [Google OAuth Login](#google-oauth-login)
- [Web Application](#web-application)
  - [Backend – Flask](#backend--flask)
  - [Frontend – HTML + Tailwind CSS](#frontend--html--tailwind-css)
  - [Authentication Flow](#authentication-flow)
  - [User Flow](#user-flow)
- [Technology Stack](#technology-stack)
- [Google OAuth Integration](#google-oauth-integration)
  - [Why OAuth?](#why-oauth)
  - [Implementation Details](#implementation-details)
  - [Security Considerations](#security-considerations)
- [How to Run the Project](#how-to-run-the-project)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Configuration](#configuration)
  - [Running the App](#running-the-app)
  - [Testing](#testing)
- [Challenges and Solutions](#challenges-and-solutions)
- [Future Scope](#future-scope)
- [Conclusion](#conclusion)
- [References](#references)
- [License](#license)

---

## Abstract

Phishing attacks are a growing cybersecurity threat, with attackers constantly devising sophisticated methods to deceive users. Traditional rule‑based filters often fail to detect novel phishing attempts. This project presents **PhishGuard AI**, a machine‑learning solution that automatically analyzes emails and messages to determine if they are phishing or legitimate. The system is trained on a diverse combination of seven public datasets, achieving **95.5% accuracy** using an XGBoost classifier with TF‑IDF features. It is deployed as a modern web application with a dark‑theme UI, featuring real‑time predictions, confidence scores, suspicious word highlighting, URL reputation checking, an interactive AI assistant, and Google OAuth login for secure access. The platform demonstrates the practical application of AI in cybersecurity and provides a foundation for further enhancements.

---

## Introduction

Phishing attacks remain one of the most prevalent cybersecurity threats, with attackers constantly evolving their techniques to bypass traditional filters. Rule‑based spam filters often fail to detect novel, cleverly disguised attacks, leaving users vulnerable to data breaches, financial loss, and identity theft. This project aims to build an intelligent system that can automatically analyze emails and messages, classify them as phishing or legitimate, and present results with transparency through additional indicators such as suspicious words and malicious URL detection. The system is trained on a large, diverse dataset and deployed as a web application with a clean, intuitive interface that includes a dark mode and Google authentication for secure, personalised access.

---

## Problem Statement

Phishing emails and fake messages are becoming increasingly difficult to identify. Users often cannot distinguish between legitimate communications and malicious ones. There is a need for an automated tool that can analyze text content and accurately flag potential phishing attempts. The system must be both accurate and transparent, offering confidence scores and explainability features (e.g., highlighting suspicious words) to help users make informed decisions. Additionally, to protect the platform itself and allow multiple users, a secure authentication mechanism is required – this project implements Google Sign‑In using OAuth 2.0.

---

## Dataset

### Data Sources

Seven publicly available phishing email datasets were obtained from Kaggle and other repositories:

| Dataset Name       | Size (KB) |
|--------------------|-----------|
| CEAS_08            | 66,311    |
| Enron              | 44,490    |
| Ling               | 9,125     |
| Nazario            | 7,629     |
| Nigeria_Fraud      | 8,977     |
| phishing_email     | 104,106   |
| SpamAssassin       | 14,531    |

### Data Combination

A custom Python script (`combine_datasets.py`) was developed to:

- Scan all CSV files in the `datasets/` folder.
- Automatically detect the text column (common names: `body`, `text`, `email`, `content`, `message`) and the label column (common names: `label`, `class`, `type`).
- Convert labels to binary (1 = phishing, 0 = legitimate) using appropriate mappings.
- Handle different encodings (e.g., `latin-1`) and skip malformed rows.
- Remove rows with empty or null text.

After merging, the combined dataset contained **83,203 samples** with a balanced class distribution:

- Phishing (1): 42,882
- Legitimate (0): 40,321

To ensure efficient training, the dataset was randomly sampled to **50,000 rows** while preserving class balance. The final dataset is saved as `combined_phishing_dataset.csv` with two columns: `text` (raw email content) and `label` (binary).

---

## Methodology

### Data Preprocessing

- **Text Cleaning:**
  - Convert all text to lowercase.
  - Remove punctuation and digits.
  - Strip extra whitespace.

### Feature Extraction – TF‑IDF

- Used `TfidfVectorizer` from scikit‑learn.
- Parameters:
  - `max_features=10000` (limit vocabulary for efficiency)
  - `ngram_range=(1,2)` (include unigrams and bigrams to capture phrases)
  - `stop_words='english'`
- Output: A sparse matrix of TF‑IDF features for each email.

### Model Selection

XGBoost (eXtreme Gradient Boosting) was chosen due to its:

- High accuracy on structured/text data.
- Ability to handle sparse matrices efficiently.
- Fast training and inference.
- Built‑in regularization to prevent overfitting.
- Feature importance scores that can be used for explainability.

### Training

- **Train/Test Split:** 80% training, 20% testing (stratified to maintain class balance).
- **XGBoost Hyperparameters:**
  - `n_estimators=200`
  - `max_depth=6`
  - `learning_rate=0.1`
  - `random_state=42`
  - `eval_metric='logloss'`
- The model was trained on the TF‑IDF transformed training data.

---

## Model Performance

The model was evaluated on the held‑out test set (4,000 samples). Performance metrics are as follows:

| Class            | Precision | Recall | F1-Score | Support |
|------------------|-----------|--------|----------|---------|
| Legitimate (0)   | 0.98      | 0.93   | 0.95     | 1,940   |
| Phishing (1)     | 0.94      | 0.98   | 0.96     | 2,060   |

- **Accuracy:** 95.5%
- **Macro Average F1:** 0.95
- **Weighted Average F1:** 0.95

**Confusion Matrix:**

| Actual \ Predicted | Legitimate | Phishing |
|--------------------|------------|----------|
| **Legitimate**     | 1,803      | 137      |
| **Phishing**       | 43         | 2,017    |

Interpretation: The model misclassifies only 137 legitimate emails as phishing (false positives) and 43 phishing emails as legitimate (false negatives), demonstrating strong overall performance.

---

## Features

### Core Prediction

- Accepts email/message text input.
- Returns binary prediction (phishing / legitimate) along with confidence score (0–100%).
- Displays probability breakdown for both classes.

### Suspicious Word Highlighting

- After prediction, the system extracts the top 5 words in the input that most strongly indicate phishing.
- These words are selected based on the product of their TF‑IDF value and the model's global feature importance.
- Displayed as colored badges below the confidence bar, providing transparency into the model's reasoning.

### URL Reputation Check

- Extracts all URLs from the input text using a regular expression.
- Compares the domain of each URL against a curated list of known phishing domains (loaded from `phishing_domains.csv` or a hardcoded fallback).
- If any malicious URL is found, a warning section appears listing the suspicious links.

### AI Agent (Chatbot)

- An interactive AI assistant that answers questions about phishing, cybersecurity, and how the model works.
- Provides instant feedback on sample emails and scan results.
- Built with a knowledge base and simulated typing delay for realism.

### Threat Meter

- A circular gauge and level segments that visually represent the threat level based on the phishing probability.
- Changes colour from green (low) to yellow (medium) to red (high).

### Scan History

- Stores the last 8 scans in the browser's memory (per session).
- Users can click on a history item to see its result again.

### Mini Stats

- Tracks number of scans, threats detected, URLs found, and clean emails during the session.

### Dark Mode

- A sun/moon icon in the header allows users to switch between light and dark themes.
- Preference is saved in the browser's `localStorage` and applied on page reload.
- All UI components are styled with Tailwind's dark mode variants (`dark:`) for a seamless experience.

### Google OAuth Login

- Secure authentication using Google Sign‑In.
- Only authenticated users can access the main dashboard.
- The user's email is displayed in the header, and a logout button is provided.

---

## Web Application

### Backend – Flask

- Loads the trained model (`model.pkl`) and TF‑IDF vectorizer (`vectorizer.pkl`) at startup.
- Uses **Flask sessions** to store user email after Google OAuth.
- Exposes a `/predict` endpoint that accepts JSON with the email text, preprocesses it, vectorizes it, and returns:
  - Prediction (0/1) and label
  - Confidence score
  - Probabilities for both classes
  - List of suspicious words
  - List of malicious URLs (if any)
- Includes helper functions for URL extraction and domain checking.
- Integrates **Authlib** for Google OAuth 2.0 flow.
- All protected routes require login via the `login_required` decorator.

### Frontend – HTML + Tailwind CSS

- Built with **Tailwind CSS** (via CDN) for a modern, responsive design.
- **Key UI Elements:**
  - Large text area for pasting email content.
  - Three sample buttons.
  - "Run Threat Scan" button with a loading spinner.
  - Result card displaying prediction, confidence bar, probabilities, suspicious word badges, and malicious URL warnings.
  - AI Agent chat interface.
  - Threat meter, mini stats, and history.
  - Dark mode toggle and logout button in the header.
  - Footer with model accuracy.

### Authentication Flow

1. Unauthenticated users are redirected from `/` to `/login`.
2. The login page features a "Sign in with Google" button.
3. Clicking initiates the OAuth flow with Google.
4. After consent, Google redirects back to `/login/google/authorized` with an authorization code.
5. The server exchanges the code for an access token, retrieves user info (email, name), and stores it in the session.
6. The user is redirected to the main dashboard, where their email appears in the top bar.

### User Flow

1. User logs in with Google.
2. On the main dashboard, they can:
   - Paste an email or click a sample button.
   - Click "Run Threat Scan".
   - View the result and additional insights (suspicious words, malicious URLs).
   - Ask the AI Agent questions.
   - See the threat meter update.
   - Check scan history and mini stats.
3. User can log out using the logout button.

---

## Technology Stack

| Component            | Technology                                |
|----------------------|-------------------------------------------|
| Programming Language | Python 3.11                               |
| Data Processing      | Pandas, NumPy                             |
| Feature Extraction   | scikit‑learn (TfidfVectorizer)            |
| Machine Learning     | XGBoost                                   |
| Web Framework        | Flask                                     |
| Authentication       | Authlib (Google OAuth 2.0)                |
| Frontend Styling     | Tailwind CSS (via CDN)                    |
| Model Serialization  | joblib                                    |
| URL Reputation       | Custom domain list (CSV / hardcoded)      |
| Dark Mode            | Tailwind dark mode + localStorage         |
| Environment Variables| python‑dotenv                             |
| Dependencies         | See `requirements.txt`                    |

---

## Google OAuth Integration

### Why OAuth?

Using Google Sign‑In provides a secure, passwordless authentication mechanism. It offloads credential management to Google and reduces the risk of weak passwords.

### Implementation Details

- **Authlib** is used to handle OAuth 2.0 flows.
- After successful login, the user's email and name are stored in Flask's session.
- The session is signed with a secret key (`SECRET_KEY`) to prevent tampering.
- All protected routes are decorated with `@login_required`, which redirects to the login page if the user is not authenticated.

### Security Considerations
- Edit .env and add:

- text
- SECRET_KEY=your-generated-secret-key
- GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
- GOOGLE_CLIENT_SECRET=your-client-secret
- The `SECRET_KEY` must be kept secret and strong (generated via `secrets.token_hex()`).
- OAuth client secret is stored in environment variables (`.env` file) and never committed to version control.
- Redirect URIs must be exactly matched in Google Cloud Console to prevent open redirect attacks.
- Sessions are configured with `SESSION_COOKIE_SECURE = True` in production (requires HTTPS).
- For local development, HTTP is acceptable; the app is configured to work with both `http://127.0.0.1:5000` and `http://localhost:5000`.

---

## How to Run the Project

### Prerequisites

- Python 3.11 (3.11.x recommended)
- pip
- Git (optional)

### Installation

1. **Clone or download the project**

   ```bash
   git clone https://github.com/your-org/phishguard.git
   cd phishguard
   
Run the Flask app

    ```bash
        python app.py
The server will start at http://127.0.0.1:5000.
Open this URL in your browser – you'll be redirected to the login page.