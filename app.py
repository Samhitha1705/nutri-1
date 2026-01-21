from flask import Flask, render_template, request, redirect, session
from db import conn, cursor
from predict import predict_bmi
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "nutri_secret"

# Make sessions persistent for 7 days
app.permanent_session_lifetime = timedelta(days=7)

# -----------------
# HOME / INDEX
# -----------------
@app.route("/")
def index():
    now = datetime.now()
    return render_template("index.html", now=now)

# -----------------
# REGISTER
# -----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    now = datetime.now()
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        age = request.form["age"]
        gender = request.form["gender"]

        cursor.execute(
            "INSERT INTO users(name,email,password,age,gender) VALUES(%s,%s,%s,%s,%s)",
            (name, email, password, age, gender)
        )
        conn.commit()
        return redirect("/login")
    return render_template("register.html", now=now)

# -----------------
# LOGIN
# -----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    now = datetime.now()
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )
        user = cursor.fetchone()

        if user:
            session.permanent = True
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            return redirect("/dashboard")
        else:
            return render_template("login.html", now=now, error="Invalid credentials")

    return render_template("login.html", now=now)

# -----------------
# DASHBOARD
# -----------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    now = datetime.now()
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "GET":
        return render_template("dashboard.html", name=session.get("user_name"), now=now)

    # POST → process BMI
    height = float(request.form["height"])
    weight = float(request.form["weight"])
    activity = request.form["activity"]

    conditions = {
        "bp": request.form.get("bp", "Normal"),
        "sugar": request.form.get("sugar", "Normal"),
        "thyroid": request.form.get("thyroid", "Normal"),
        "pcod": request.form.get("pcod", "No"),
        "vitamins": request.form.getlist("vitamins"),
        "cholesterol": request.form.get("cholesterol", "Normal"),
        "liver_kidney": request.form.get("liver_kidney", "No")
    }

    # Get user age and gender
    cursor.execute("SELECT age, gender FROM users WHERE id=%s", (session["user_id"],))
    user = cursor.fetchone()
    age, gender = user[0], user[1]

    # Predict BMI, category, calorie, diet recommendations
    bmi, category, calorie, diet = predict_bmi(height, weight, age, gender, activity)

    # Save metrics
    cursor.execute("""
        INSERT INTO health_metrics
        (user_id,height,weight,bmi,category,activity_level,calorie_need)
        VALUES(%s,%s,%s,%s,%s,%s,%s)
    """, (session["user_id"], height, weight, bmi, category, activity, calorie))

    # Save conditions
    cursor.execute("""
        INSERT INTO user_conditions
        (user_id, bp, sugar, thyroid, pcod, vitamin_deficiencies, cholesterol, liver_kidney)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        session["user_id"],
        conditions["bp"],
        conditions["sugar"],
        conditions["thyroid"],
        conditions["pcod"],
        ",".join(conditions["vitamins"]),
        conditions["cholesterol"],
        conditions["liver_kidney"]
    ))

    conn.commit()

    return render_template("result.html",
                           bmi=bmi,
                           category=category,
                           calorie=calorie,
                           diet=diet,
                           now=now)

# -----------------
# HISTORY
# -----------------
@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect("/login")

    cursor.execute("""
        SELECT 
            h.created_at,
            h.height,
            h.weight,
            h.bmi,
            h.category,
            h.activity_level,
            h.calorie_need,
            c.bp,
            c.sugar,
            c.thyroid,
            c.pcod,
            c.vitamin_deficiencies,
            c.cholesterol,
            c.liver_kidney
        FROM health_metrics h
        LEFT JOIN user_conditions c
        ON h.user_id = c.user_id
        WHERE h.user_id = %s
        ORDER BY h.created_at DESC
    """, (session["user_id"],))

    data = cursor.fetchall()
    now = datetime.now()
    return render_template("history.html", data=data, now=now)

# -----------------
# LOGOUT
# -----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# -----------------
# MAIN
# -----------------
if __name__ == "__main__":
    app.run(debug=True)
