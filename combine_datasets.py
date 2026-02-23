import pandas as pd
import glob
import os

# ===== CONFIGURATION =====
DATASET_FOLDER = "datasets"  # folder containing your CSVs
OUTPUT_FILE = "combined_phishing_dataset.csv"
# =========================

# Get all CSV files in the folder
csv_files = glob.glob(os.path.join(DATASET_FOLDER, "*.csv"))
print(f"Found {len(csv_files)} CSV files.")

# Common column names for text and label (adjust if your files use different names)
possible_text_cols = ['text', 'email', 'body', 'content', 'message', 'Email Text', 'Text']
possible_label_cols = ['label', 'class', 'type', 'Label', 'Email Type', 'spam', 'phishing']

dataframes = []

for file in csv_files:
    print(f"\nProcessing {os.path.basename(file)}...")
    df = pd.read_csv(file, encoding='latin-1', engine='python', on_bad_lines='skip')  # handle encoding issues

    # Find the text column
    text_col = None
    for col in possible_text_cols:
        if col in df.columns:
            text_col = col
            break
    if text_col is None:
        print(f"  Could not find text column in {file}, skipping.")
        continue
    print(f"  Using text column: '{text_col}'")

    # Find the label column
    label_col = None
    for col in possible_label_cols:
        if col in df.columns:
            label_col = col
            break
    if label_col is None:
        print(f"  Could not find label column in {file}, skipping.")
        continue
    print(f"  Using label column: '{label_col}'")

    # Keep only the two columns we need
    df = df[[text_col, label_col]].copy()
    df.rename(columns={text_col: 'text', label_col: 'label'}, inplace=True)

    # Convert labels to binary (1 = phishing, 0 = legitimate)
    # Handle various formats
    if df['label'].dtype == 'object':  # string column
        # Common mappings – you may need to adjust based on your actual values
        df['label'] = df['label'].map({
            'phishing': 1, 'Phishing': 1, 'spam': 1, '1': 1, 'yes': 1,
            'legitimate': 0, 'Legitimate': 0, 'ham': 0, '0': 0, 'no': 0,
            'safe': 0, 'benign': 0
        }).fillna(0).astype(int)
    else:
        # Assume numeric: if >0.5 then phishing
        df['label'] = (df['label'] > 0.5).astype(int)

    # Drop rows with empty text
    df = df[df['text'].notna() & (df['text'].str.strip() != '')]

    print(f"  Added {len(df)} rows.")
    dataframes.append(df)

if dataframes:
    combined = pd.concat(dataframes, ignore_index=True)
    print(f"\n✅ Combined dataset has {len(combined)} rows.")
    print(f"Class distribution:\n{combined['label'].value_counts()}")

    # Optional: sample if too large (e.g., keep 50k rows for faster training)
    if len(combined) > 50000:
        combined = combined.sample(n=50000, random_state=42)
        print(f"Sampled down to {len(combined)} rows.")

    combined.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved to {OUTPUT_FILE}")
else:
    print("No valid data found.")