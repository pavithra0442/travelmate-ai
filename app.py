from flask import Flask, render_template, request
import pickle
import re

app = Flask(__name__)

# Load trained model and encoders
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

with open("encoders.pkl", "rb") as f:
    le_from, le_to, le_pref, le_mode = pickle.load(f)

# Dummy travel details (for displaying cost & time)
travel_details = {
    ("Kochi", "Bangalore"): {
        "train": {"cost": 850, "time": "10 hours", "comfort": "Medium"},
        "bus": {"cost": 1200, "time": "12 hours", "comfort": "Low"},
        "flight": {"cost": 3500, "time": "1 hour", "comfort": "High"}
    },
    ("Delhi", "Mumbai"): {
        "train": {"cost": 1500, "time": "16 hours", "comfort": "Medium"},
        "bus": {"cost": 2000, "time": "20 hours", "comfort": "Low"},
        "flight": {"cost": 5000, "time": "2 hours", "comfort": "High"}
    },
    ("Chennai", "Bangalore"): {
        "train": {"cost": 600, "time": "6 hours", "comfort": "Medium"},
        "bus": {"cost": 800, "time": "7 hours", "comfort": "Low"},
        "flight": {"cost": 2500, "time": "1 hour", "comfort": "High"}
    },
    ("Hyderabad", "Mumbai"): {
        "train": {"cost": 1200, "time": "14 hours", "comfort": "Medium"},
        "bus": {"cost": 1500, "time": "16 hours", "comfort": "Low"},
        "flight": {"cost": 4000, "time": "1.5 hours", "comfort": "High"}
    },
    ("Trivandrum", "Chennai"): {
        "train": {"cost": 700, "time": "8 hours", "comfort": "Medium"},
        "bus": {"cost": 900, "time": "9 hours", "comfort": "Low"},
        "flight": {"cost": 3000, "time": "1 hour", "comfort": "High"}
    },
    ("Mumbai", "Pune"): {
        "train": {"cost": 300, "time": "3 hours", "comfort": "Medium"},
        "bus": {"cost": 400, "time": "4 hours", "comfort": "Low"},
        "flight": {"cost": 2000, "time": "45 minutes", "comfort": "High"}
    }
}

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    user_input = ""

    if request.method == "POST":
        user_input = request.form["user_input"]

        # Extract cities
        pattern = r"from\s+(\w+)\s+to\s+(\w+)"
        match = re.search(pattern, user_input, re.IGNORECASE)

        if match:
            from_city = match.group(1).capitalize()
            to_city = match.group(2).capitalize()

            # Detect preference
            if "cheap" in user_input.lower():
                preference = "cheapest"
            elif "fast" in user_input.lower():
                preference = "fastest"
            elif "comfort" in user_input.lower() or "luxury" in user_input.lower():
                preference = "comfort"
            else:
                preference = "cheapest"

            try:
                # Encode inputs
                encoded_input = [[
                    le_from.transform([from_city])[0],
                    le_to.transform([to_city])[0],
                    le_pref.transform([preference])[0]
                ]]

                # Predict using ML model
                prediction = model.predict(encoded_input)[0]
                predicted_mode = le_mode.inverse_transform([prediction])[0]

                # Get travel details
                route_key = (from_city, to_city)

                if route_key in travel_details:
                    details = travel_details[route_key][predicted_mode]
                    result = {
                        "mode": predicted_mode.capitalize(),
                        "cost": details["cost"],
                        "time": details["time"],
                        "comfort": details["comfort"]
                    }
                else:
                    result = {
                        "mode": "Route Not Supported"
                    }

            except:
                result = {
                    "mode": "Route Not Supported"
                }

        else:
            result = {
                "mode": "Invalid Input Format"
            }

    return render_template("index.html", result=result, user_input=user_input)


if __name__ == "__main__":
    app.run(debug=True)