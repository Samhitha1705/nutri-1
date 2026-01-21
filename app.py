from flask import Flask, render_template, request, redirect, session
from db import conn, cursor
from predict import predict_bmi
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "nutri_secret"
app.permanent_session_lifetime = timedelta(days=7)

# -----------------
# HOME
# -----------------
@app.route("/")
def index():
    return render_template("index.html", now=datetime.now())

# -----------------
# REGISTER
# -----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        cursor.execute(
            """
            INSERT INTO users (name, email, password, age, gender)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                request.form["name"],
                request.form["email"],
                request.form["password"],
                int(request.form["age"]),
                request.form["gender"]
            )
        )
        conn.commit()
        return redirect("/login")
    return render_template("register.html", now=datetime.now())

# -----------------
# LOGIN
# -----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        cursor.execute(
            "SELECT id, name, age, gender FROM users WHERE email=%s AND password=%s",
            (request.form["email"], request.form["password"])
        )
        user = cursor.fetchone()

        if user:
            session.permanent = True
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            session["age"] = user[2]
            session["gender"] = user[3]
            return redirect("/dashboard")

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

# -----------------
# DASHBOARD
# -----------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "GET":
        return render_template(
            "dashboard.html",
            name=session["user_name"],
            now=datetime.now()
        )

    # -------- POST --------
    try:
        height = float(request.form["height"])
        weight = float(request.form["weight"])
        activity = request.form["activity"]
    except ValueError:
        return render_template(
            "dashboard.html",
            name=session["user_name"],
            error="Invalid input",
            now=datetime.now()
        )

    # Collect conditions from form
    conditions = {
        "bp": request.form.get("bp", "Normal"),
        "sugar": request.form.get("sugar", "Normal"),
        "thyroid": request.form.get("thyroid", "Normal"),
        "pcod": request.form.get("pcod", "No"),
        "vitamins": request.form.getlist("vitamins"),
        "cholesterol": request.form.get("cholesterol", "Normal"),
        "liver_kidney": request.form.get("liver_kidney", "Normal")
    }

    # -------- PREDICT BMI & DIET --------
    bmi, category, calorie, diet = predict_bmi(
        height,
        weight,
        int(session["age"]),
        session["gender"],
        activity
    )

    bmi = float(bmi)
    calorie = int(calorie)

    # 1️⃣ Save health metrics
    cursor.execute("""
        INSERT INTO health_metrics
        (user_id, height, weight, bmi, category, activity_level, calorie_need)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        RETURNING id
    """, (
        session["user_id"],
        height,
        weight,
        bmi,
        category,
        activity,
        calorie
    ))
    metric_id = cursor.fetchone()[0]

    # 2️⃣ Save diet recommendation
    cursor.execute("""
        INSERT INTO diet_recommendations
        (user_id, recommendation, height, weight, bmi, category,
         activity, calories, bp, sugar, thyroid, pcos)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        session["user_id"],
        ",".join(diet),
        height,
        weight,
        bmi,
        category,
        activity,
        calorie,
        conditions["bp"],
        conditions["sugar"],
        conditions["thyroid"],
        conditions["pcod"]
    ))

    # 3️⃣ Save user conditions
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

    return render_template(
        "result.html",
        bmi=bmi,
        category=category,
        calorie=calorie,
        diet=diet,
        conditions=conditions,
        now=datetime.now()
    )

# -----------------
# HISTORY
# -----------------
@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect("/login")

    # Fetch diet recommendations + user conditions (14 columns)
    cursor.execute("""
        SELECT
            d.created_at,
            d.height,
            d.weight,
            d.bmi,
            d.category,
            d.activity,
            d.calories,
            d.bp,
            d.sugar,
            d.thyroid,
            d.pcos,
            c.vitamin_deficiencies,
            c.cholesterol,
            c.liver_kidney
        FROM diet_recommendations d
        LEFT JOIN user_conditions c
        ON d.user_id = c.user_id
        WHERE d.user_id = %s
        ORDER BY d.created_at DESC
    """, (session["user_id"],))

    data = cursor.fetchall()

    return render_template(
        "history.html",
        data=data,
        now=datetime.now()
    )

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
