# Practical Application
#
# Phishing Detection: Analyzes emails and links to detect phishing attempts
#
# Steps to Build a Phishing Detection Model:
# 1. Collect and prepare a dataset of labeled email messages
# 2. Extract important features (URLs, keywords, message structure)
# 3. Train a machine learning model (such as Random Forest or Neural Network)
# 4. Test the model and evaluate its accuracy

import pandas as pd
import re
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import os
import imaplib
import email
import kagglehub
import random

# Download latest version
path = kagglehub.dataset_download("balaka18/email-spam-classification-dataset-csv")
print("Path to dataset files:", path)

# Load KaggleHub dataset
csv_path = os.path.join(path, 'emails.csv')  # Adjust filename if needed
if not os.path.exists(csv_path):
    print('emails.csv not found in KaggleHub dataset. Please check the dataset contents.')
    exit(1)

phish_data = pd.read_csv(csv_path)
phish_data = phish_data.dropna(subset=['text', 'spam'])  # Adjust columns if needed

# Convert all values in the 'text' column to strings
phish_data['text'] = phish_data['text'].astype(str)

# Feature extraction
def extract_features(email_text):
    url_count = len(re.findall(r'https?://\S+', email_text))
    suspicious_keywords = ['verify', 'account', 'login', 'password', 'urgent', 'click', 'bank', 'update']
    keyword_count = sum(1 for kw in suspicious_keywords if kw in email_text.lower())
    length = len(email_text)
    return [url_count, keyword_count, length]

X = phish_data['text'].apply(extract_features).tolist()
y = phish_data['spam']

# Train model
# We used Random Forest classification because:
# - It is robust to noisy data and works well with a mix of features (like URLs, keywords, and message length).
# - It can handle both categorical and numerical data.
# - It reduces overfitting by averaging multiple decision trees.
# - It is easy to train and interpret for phishing detection tasks.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)
print('Accuracy:', accuracy_score(y_test, clf.predict(X_test)))

# Access Gmail and classify emails
# Scan 5 random emails in Gmail and show only phishing emails
gmail_user = 'your email'  # Your Gmail address
gmail_pass = 'your app password'  # Your app password
mail = imaplib.IMAP4_SSL('imap.gmail.com')
mail.login(gmail_user, gmail_pass)
mail.select('inbox')
result, data = mail.search(None, 'ALL')
email_ids = data[0].split()
random_ids = random.sample(email_ids, min(5, len(email_ids)))
report_lines = []
print("\nPhishing Emails Detected (Random 5):")
for eid in random_ids:
    result, msg_data = mail.fetch(eid, '(RFC822)')
    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email)
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                body += part.get_payload(decode=True).decode(errors='ignore')
    else:
        body = msg.get_payload(decode=True).decode(errors='ignore')
    features = extract_features(body)
    prediction = clf.predict([features])[0]
    if prediction == 1:
        subject = msg['subject'] if msg['subject'] else '(No Subject)'
        print(f"Subject: {subject}")
        print(body[:200])  # Show first 200 chars of email body
        print('-'*40)
        report_lines.append(f"Subject: {subject}\n{body[:200]}\n{'-'*40}\n")
mail.logout()

# Save phishing report to file
report_path = os.path.join(os.path.dirname(__file__), 'phishing_report.txt')
if not report_lines:
    report_lines.append('No phishing emails detected in the scanned sample.\n')
with open(report_path, 'w', encoding='utf-8') as f:
    f.writelines(report_lines)
print(f"\nPhishing report saved to: {report_path}")