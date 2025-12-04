from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import re
import numpy as np
import joblib
import tensorflow as tf

app = Flask(__name__)


# Load Model + Transformers

model = tf.keras.models.load_model("Models/cnn_gru_model_reg.h5")
qt = joblib.load("Models/quantile_transformer.sav")
final_cols = joblib.load("Models/final_columns.sav")
label_encoders = joblib.load("Models/label_encoders.sav")


# Helper function: preprocess input row

def preprocess_input(data_dict):
    """
    Convert form inputs into a processed NN-ready tensor.
    """

    # 1. Encode categorical inputs using stored label encoders
    for col, le in label_encoders.items():
        if col in data_dict:
            value = data_dict[col]
            # Check if value is numeric string (form sends "0", "1", "2", etc.)
            try:
                # Try to convert to int to check if it's numeric
                int_val = int(value)
                # If it's numeric, it means form sent encoded value
                # We need to get the original label from encoder classes
                if int_val < len(le.classes_):
                    # Use the class at that index
                    original_label = le.classes_[int_val]
                    data_dict[col] = le.transform([original_label])[0]
                else:
                    # If index out of range, use first class as default
                    data_dict[col] = le.transform([le.classes_[0]])[0]
            except (ValueError, TypeError):
                # Value is not numeric, try to transform directly
                try:
                    if value in le.classes_:
                        data_dict[col] = le.transform([value])[0]
                    else:
                        # If value not in classes, use first class as default
                        data_dict[col] = le.transform([le.classes_[0]])[0]
                except Exception:
                    # Fallback: use first class
                    data_dict[col] = le.transform([le.classes_[0]])[0]

    # 2. Convert numerical values
    for key in data_dict:
        if key not in label_encoders:
            try:
                data_dict[key] = float(data_dict[key])
            except (ValueError, TypeError):
                data_dict[key] = 0.0  # Default to 0 if conversion fails

    # 3. Build full feature vector in correct column order
    row = []
    for col in final_cols:
        row.append(data_dict.get(col, 0.0))  # missing cols default to zero

    row = np.array(row).reshape(1, -1)

    # 4. Quantile transform
    row_q = qt.transform(row)

    # 5. Add channel dimension for CNN+GRU
    row_dl = row_q[..., np.newaxis]

    return row_dl



# Routes


@app.route("/predict", methods=["POST"])
def predict():
    try:
        # Get form data and preserve original values for display
        form_data = request.form.to_dict()
        # Debug: Print form data to console (remove in production if needed)
        print("Form data received:", form_data)
        # Create a copy for preprocessing (preprocessing modifies the dict)
        form_data_copy = form_data.copy()

        # Preprocess
        x_dl = preprocess_input(form_data_copy)
        print(len(x_dl[0]))

        # Model prediction (log target)
        y_pred_log = model.predict(x_dl)[0][0]

        # Convert log target back to original scale
        y_pred = np.expm1(y_pred_log)
        
        # Extract numeric value for analysis
        dosage_value = float(f"{y_pred:.2f}")

        return render_template(
            "result.html",
            prediction=f"{y_pred:.2f} mg/m²",
            dosage_value=dosage_value,
            form_data=form_data
        )

    except Exception as e:
        return render_template(
            "result.html",
            prediction=f"Error: {str(e)}",
            dosage_value=0,
            form_data={},
            error=str(e)
        )


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "GET":
        return render_template("signup.html")
    else:
        username = request.form.get('user','')
        name = request.form.get('name','')
        email = request.form.get('email','')
        number = request.form.get('mobile','')
        password = request.form.get('password','')

        # Server-side validation
        username_pattern = r'^.{6,}$'
        name_pattern = r'^[A-Za-z ]{3,}$'
        email_pattern = r'^[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}$'
        mobile_pattern = r'^[6-9][0-9]{9}$'
        password_pattern = r'^(?=.*\d)(?=.*[a-z])(?=.*[A-Z]).{8,}$'

        if not re.match(username_pattern, username):
            return render_template("signup.html", message="Username must be at least 6 characters.")
        if not re.match(name_pattern, name):
            return render_template("signup.html", message="Full Name must be at least 3 letters, only letters and spaces allowed.")
        if not re.match(email_pattern, email):
            return render_template("signup.html", message="Enter a valid email address.")
        if not re.match(mobile_pattern, number):
            return render_template("signup.html", message="Mobile must start with 6-9 and be 10 digits.")
        if not re.match(password_pattern, password):
            return render_template("signup.html", message="Password must be at least 8 characters, with an uppercase letter, a number, and a lowercase letter.")

        con = sqlite3.connect('signup.db')
        cur = con.cursor()
        cur.execute("SELECT 1 FROM info WHERE user = ?", (username,))
        if cur.fetchone():
            con.close()
            return render_template("signup.html", message="Username already exists. Please choose another.")
        
        cur.execute("insert into `info` (`user`,`name`, `email`,`mobile`,`password`) VALUES (?, ?, ?, ?, ?)",(username,name,email,number,password))
        con.commit()
        con.close()
        return redirect(url_for('login'))

@app.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "GET":
        return render_template("signin.html")
    else:
        mail1 = request.form.get('user','')
        password1 = request.form.get('password','')
        con = sqlite3.connect('signup.db')
        cur = con.cursor()
        cur.execute("select `user`, `password` from info where `user` = ? AND `password` = ?",(mail1,password1,))
        data = cur.fetchone()

        if data == None:
            return render_template("signin.html", message="Invalid username or password.")    

        elif mail1 == 'admin' and password1 == 'admin':
            return render_template("home.html")

        elif mail1 == str(data[0]) and password1 == str(data[1]):
            return render_template("home.html")
        else:
            return render_template("signin.html", message="Invalid username or password.")

@app.route('/')
def index():
	return render_template('index.html')

@app.route('/home')
def home():
	return render_template('home.html')

@app.route('/graphs')
def graphs():
	return render_template('graphs.html')

@app.route('/logon')
def logon():
	return render_template('signup.html')

@app.route('/login')
def login():
	return render_template('signin.html')


if __name__ == "__main__":
    app.run(debug=False)
