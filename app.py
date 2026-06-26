from flask import Flask, render_template, request, redirect, url_for, flash, session,jsonify
import mysql.connector
import pandas as pd
import joblib   # for loading model

app = Flask(__name__)
app.secret_key = "secret123"


import pandas as pd
import matplotlib.pyplot as plt

# Load the CSV file
df = pd.read_csv('2022-06-08-enriched.csv')

# Count occurrences of each severity level
severity_counts = df['severity'].value_counts()

# Plot bar chart
plt.figure(figsize=(8,6))
severity_counts.plot(kind='bar', color='skyblue')
plt.title('Severity Distribution')
plt.xlabel('Severity')
plt.ylabel('Count')
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()

# Save the figure to a file
plt.savefig('static/image/severity_distribution.png')  # You can change the file name or path
# -------------------------------
# Load ML Model
# -------------------------------
model = joblib.load("cybersecurity_model.pkl")
le = joblib.load("label_encoder.pkl")

# -------------------------------
# MySQL Connection
# -------------------------------
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        port="3307",
        user="root",
        password="root",
        database="cybersecurity_db"
    )

# -------------------------------
# Home
# -------------------------------
@app.route('/')
def index():
    return render_template('index.html')




@app.route('/viewusers')
def viewusers():

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template("view_users.html", users=users)


@app.route('/ThreatReports')
def ThreatReports():

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Threats")
        users = cursor.fetchall()
        cursor.close()
        conn.close()

        return render_template("ThreatReports.html", users=users)



# -------------------------------
# User Dashboard
# -------------------------------
@app.route('/user_dashboard')
def user_dashboard():
    if 'user' in session:
        return render_template('user_dashboard.html')
    else:
        return redirect(url_for('login'))

# -------------------------------
# User Login
# -------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            session["user"] = user[1]
            flash("Login Successful ✅")
            return redirect(url_for("user_dashboard"))
        else:
            flash("Invalid Email or Password ❌")
            return redirect(url_for("login"))

    return render_template("login.html")

#forgot password

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        pwd = request.form['new_password']
        cnf_pwd = request.form['confirm_password']
        if pwd==cnf_pwd:
           conn = get_db_connection()
           cursor = conn.cursor()
           sqlquery="update users set password=%s where email=%s"
           values=(cnf_pwd,email)
           cursor.execute(sqlquery,values) 
           conn.commit()
           conn.close()
           return redirect(url_for('login'))
        else:
           return redirect(url_for('login'))  # change if your login route name is different

    return render_template('forgot_password.html')

# -------------------------------
# Register
# -------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form.get("fullname")
        email = request.form.get("email")
        password = request.form.get("password")

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO users (fullname, email, password) VALUES (%s, %s, %s)",
                (fullname, email, password)
            )
            conn.commit()

            cursor.close()
            conn.close()

            flash("Registered Successfully!")
            return redirect(url_for("login"))
        

        except Exception as e:
            flash("Error: " + str(e))
            return redirect(url_for("register"))

    return render_template("register.html")




# -------------------------------
# Admin Login
# -------------------------------
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')

        if username == "admin" and password == "admin":
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid Login")

    return render_template("admin_login.html")

# -------------------------------
# Admin Dashboard
# -------------------------------
@app.route('/admin_dashboard')
def admin_dashboard():
    if session.get('admin'):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        cursor.close()
        
        cursor1 = conn.cursor()
        cursor1.execute("SELECT * FROM threats")
        threats = cursor1.fetchall()
        cursor1.close()
        conn.close()
        
        return render_template("admin_dashboard.html", users=users,threats=threats)
    else:
        return redirect(url_for('admin_login'))



# -------------------------------
# Delete delete_threat
# -------------------------------
@app.route('/delete_threat/<int:id>')
def delete_threat(id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM threats WHERE id=%s", (id,))
    conn.commit()

    cursor.close()
    conn.close()

    flash("Threat is Deleted Successfully")
    return redirect(url_for("ThreatReports"))

# -------------------------------
# Delete User
# -------------------------------
@app.route('/delete_user/<int:id>')
def delete_user(id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id=%s", (id,))
    conn.commit()

    cursor.close()
    conn.close()
    flash("User Deleted Successfully")
    return redirect(url_for('viewusers'))

# -------------------------------
# Prediction
# -------------------------------from flask import jsonify

@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    short_description = request.form['short_description']
    cvss = float(request.form['cvss'])
    complexity = request.form['complexity']

    from datetime import date
    today = date.today()
    
    data = pd.DataFrame({
        "short_description": [short_description],
        "cvss": [cvss],
        "complexity": [complexity]
    })

    prediction = model.predict(data)
    probabilities = model.predict_proba(data)

    result = str(le.inverse_transform(prediction)[0])
    score = float(max(probabilities[0])) * 100  # ✅ convert to %

    confidence = round(score, 2)

    print(f"Prediction: {result}")
    print(f"Confidence: {confidence}%")

    # DB Save
    conn = get_db_connection()
    cursr = conn.cursor()

    sqlquery = """
    INSERT INTO threats(short_description, cvss, complexity, uploadtime, prediction)
    VALUES (%s, %s, %s, %s, %s)
    """
    values = (short_description, cvss, complexity, today, result)

    cursr.execute(sqlquery, values)
    conn.commit()

    # ✅ RETURN JSON (NOT HTML)
    return jsonify({
        "prediction": result,
        "confidence": confidence
    })

# -------------------------------
# Logout (FIXED)
# -------------------------------
@app.route('/logout')
def logout():
    session.clear()   # remove user/admin session
    flash("Logged out successfully ✅")
    return redirect(url_for('index'))   # ✅ correct home page

# -------------------------------
# Run
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)