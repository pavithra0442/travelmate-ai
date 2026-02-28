import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
import pickle

# Load dataset
data = pd.read_csv("dataset.csv")

# Encode categorical columns
le_from = LabelEncoder()
le_to = LabelEncoder()
le_pref = LabelEncoder()
le_mode = LabelEncoder()

data["from_city"] = le_from.fit_transform(data["from_city"])
data["to_city"] = le_to.fit_transform(data["to_city"])
data["preference"] = le_pref.fit_transform(data["preference"])
data["best_mode"] = le_mode.fit_transform(data["best_mode"])

# Features and target
X = data[["from_city", "to_city", "preference"]]
y = data["best_mode"]

# Train model
model = DecisionTreeClassifier()
model.fit(X, y)

# Save model and encoders
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("encoders.pkl", "wb") as f:
    pickle.dump((le_from, le_to, le_pref, le_mode), f)

print("Model trained and saved successfully!")