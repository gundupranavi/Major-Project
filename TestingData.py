import joblib
import pandas as pd

# Load model
model = joblib.load("cybersecurity_model.pkl")
le = joblib.load("label_encoder.pkl")

# New data
new_data = pd.DataFrame({
    "short_description": ["SQL injection vulnerability in login page"],
    "cvss": [9.8],
    "complexity": ["LOW"]
})

# Predict
prediction = model.predict(new_data)

# Convert back to label
result = le.inverse_transform(prediction)

print("Predicted Severity:", result[0])