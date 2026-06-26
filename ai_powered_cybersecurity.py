

import pandas as pd

# Load dataset
df = pd.read_csv("2022-06-08-enriched.csv")

# Select useful columns
df = df[["short_description", "cvss", "complexity", "severity"]]

# Drop missing values
df = df.dropna()

# Convert categorical columns
from sklearn.preprocessing import LabelEncoder

le_severity = LabelEncoder()
df["severity"] = le_severity.fit_transform(df["severity"])

le_complexity = LabelEncoder()
df["complexity"] = le_complexity.fit_transform(df["complexity"])

# Convert text → numerical using TF-IDF
from sklearn.feature_extraction.text import TfidfVectorizer

tfidf = TfidfVectorizer(max_features=500)
text_features = tfidf.fit_transform(df["short_description"]).toarray()

# Combine all features
import numpy as np

X = np.hstack((text_features, df[["cvss", "complexity"]].values))
y = df["severity"]

# Train-test split
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier()
model.fit(X_train, y_train)

# Predict
y_pred = model.predict(X_test)

# Evaluate
from sklearn.metrics import accuracy_score, classification_report

print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

import pandas as pd

# Load dataset
df = pd.read_csv("2022-06-08-enriched.csv")

# Select important columns
df = df[["short_description", "cvss", "complexity", "severity"]]
df = df.dropna()

# Encode target
from sklearn.preprocessing import LabelEncoder

le = LabelEncoder()
df["severity"] = le.fit_transform(df["severity"])

# Train-test split
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    df[["short_description", "cvss", "complexity"]],
    df["severity"],
    test_size=0.2,
    random_state=42
)

# Preprocessing pipeline
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

preprocessor = ColumnTransformer(
    transformers=[
        ("text", TfidfVectorizer(max_features=1000, ngram_range=(1,2)), "short_description"),
        ("num", StandardScaler(), ["cvss"]),
        ("cat", OneHotEncoder(), ["complexity"])
    ]
)

# Use XGBoost (better accuracy)
from xgboost import XGBClassifier
from sklearn.pipeline import Pipeline

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42
    ))
])

# Train
model.fit(X_train, y_train)

# Predict
y_pred = model.predict(X_test)

# Evaluate
from sklearn.metrics import accuracy_score, classification_report

print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

import joblib

# Save model
joblib.dump(model, "cybersecurity_model.pkl")

# Save label encoder also (important!)
joblib.dump(le, "label_encoder.pkl")

