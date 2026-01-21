# train_model.py
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# -----------------------------
# Step 1: Load the dataset
# -----------------------------
data = pd.read_csv("data.csv")

# Check columns
print("Columns in data:", data.columns.tolist())

# -----------------------------
# Step 2: Encode categorical columns
# -----------------------------
# Gender and Activity Level
gender_enc = LabelEncoder()
activity_enc = LabelEncoder()

data["gender_enc"] = gender_enc.fit_transform(data["gender"])
data["activity_enc"] = activity_enc.fit_transform(data["activity_level"])

# Save encoders
joblib.dump(gender_enc, "gender.pkl")
joblib.dump(activity_enc, "activity.pkl")

# -----------------------------
# Step 3: Prepare features & target
# -----------------------------
X = data[["height", "weight", "age", "gender_enc", "activity_enc"]]
y = data["bmi"]

# Split into training and testing sets (optional)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# -----------------------------
# Step 4: Train model
# -----------------------------
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Optional: evaluate
score = model.score(X_test, y_test)
print(f"Model R^2 score on test set: {score:.2f}")

# -----------------------------
# Step 5: Save model
# -----------------------------
joblib.dump(model, "model.pkl")
print("✅ model.pkl saved successfully")
print("✅ Encoders saved: gender.pkl, activity.pkl")
