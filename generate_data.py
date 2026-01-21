import pandas as pd
import numpy as np

# Number of sample rows you want
num_rows = 500

data = []

for _ in range(num_rows):
    height = np.random.randint(150, 190)  # height in cm
    weight = np.random.randint(45, 100)   # weight in kg
    age = np.random.randint(18, 60)       # age in years
    gender = np.random.choice(['Male', 'Female'])
    activity = np.random.choice(['Low', 'Medium', 'High'])
    
    # BMI calculation
    bmi = weight / ((height / 100) ** 2)
    
    # BMI category
    if bmi < 18.5:
        category = "underweight"
    elif bmi < 25:
        category = "normal"
    elif bmi < 30:
        category = "overweight"
    else:
        category = "obese"
    
    # Calorie need based on activity
    calorie = 2000
    if activity == "High":
        calorie = 2500
    elif activity == "Low":
        calorie = 1800
    
    data.append([height, weight, age, gender, activity, round(bmi,1), category, calorie])

# Create DataFrame
df = pd.DataFrame(data, columns=[
    'height', 'weight', 'age', 'gender', 'activity_level', 'bmi', 'category', 'calorie_need'
])

# Save to CSV in the project folder
df.to_csv("data.csv", index=False)
print("✅ data.csv generated with", num_rows, "rows")
