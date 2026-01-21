import joblib

# -----------------------------
# Load trained model and encoders
# -----------------------------
model = joblib.load("model.pkl")
gender_enc = joblib.load("gender.pkl")
activity_enc = joblib.load("activity.pkl")

# -----------------------------
# Helper: BMI category
# -----------------------------
def get_bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

# -----------------------------
# Helper: Calorie needs based on activity
# -----------------------------
def get_calorie_needs(activity):
    if activity == "Low":
        return 1800
    elif activity == "Medium":
        return 2000
    else:  # High
        return 2500

# -----------------------------
# Helper: Diet recommendations
# -----------------------------
def get_diet_recommendations(gender, bmi_category):
    recommendations = []

    if gender == "Male":
        recommendations.append("Include protein-rich foods like eggs, chicken, fish, legumes.")
        recommendations.append("Maintain fiber intake: whole grains, vegetables, fruits.")
        recommendations.append("Stay hydrated and limit sugary drinks.")

        if bmi_category == "Underweight":
            recommendations.append("Increase calorie intake with healthy fats: nuts, avocado, olive oil.")
        elif bmi_category in ["Overweight", "Obese"]:
            recommendations.append("Reduce sugar and fried foods; focus on portion control.")

        recommendations.append("Monitor blood pressure and blood sugar regularly.")
        recommendations.append("Include iron and vitamin-rich foods: spinach, nuts, fortified cereals.")
        recommendations.append("For thyroid support: include iodine-rich foods like eggs and dairy.")

    else:  # Female
        recommendations.append("Include iron-rich foods: spinach, lentils, lean meats.")
        recommendations.append("Ensure calcium and vitamin D intake: dairy, eggs, fortified products.")
        recommendations.append("Maintain balanced protein, carbs, and healthy fats.")

        if bmi_category == "Underweight":
            recommendations.append("Increase calorie intake with nuts, seeds, and whole grains.")
        elif bmi_category in ["Overweight", "Obese"]:
            recommendations.append("Limit processed sugars, fried foods; eat more vegetables and protein.")

        recommendations.append("For PCOD: focus on low-GI foods, regular protein intake, avoid sugary snacks.")
        recommendations.append("Monitor thyroid and iron levels regularly.")

    return recommendations

# -----------------------------
# Main prediction function
# -----------------------------
def predict_bmi(height, weight, age, gender, activity_level):
    # Encode categorical values
    gender_val = gender_enc.transform([gender])[0]
    activity_val = activity_enc.transform([activity_level])[0]

    # Predict BMI
    bmi_pred = model.predict([[height, weight, age, gender_val, activity_val]])[0]
    bmi_category = get_bmi_category(bmi_pred)
    calorie_need = get_calorie_needs(activity_level)
    diet_rec = get_diet_recommendations(gender, bmi_category)

    # Convert all numbers to native Python types
    return round(float(bmi_pred), 2), bmi_category, float(calorie_need), diet_rec
