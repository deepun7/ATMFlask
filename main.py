from flask import Flask, render_template, request, redirect, url_for, session
from accounts import Accounts

app = Flask(__name__)
app.secret_key = "atm_secret_key"




@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        acc = request.form["account"]
        pin = request.form["pin"]

        if acc not in Accounts:
            error = "Account does not exist"
        elif Accounts[acc]["AccountStatus"] != "Active":
            error = "Account is blocked"
        elif str(Accounts[acc]["Pin"]) != pin:
            error = "Invalid PIN"
        else:
            session["account"] = acc
            return redirect(url_for("dashboard"))

    return render_template("login.html", error=error)




@app.route("/dashboard")
def dashboard():
    if "account" not in session:
        return redirect(url_for("login"))
    acc = session["account"]
    name = Accounts[acc]["AccountHolderName"]
    return render_template("dashboard.html", name=name)




@app.route("/balance")
def balance():
    if "account" not in session:
        return redirect(url_for("login"))
    acc = session["account"]
    bal = Accounts[acc]["Balance"]
    return render_template("balance.html", balance=bal)




@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if "account" not in session:
        return redirect(url_for("login"))

    acc = session["account"]
    error = None
    success = None

    if request.method == "POST":
        try:
            amount = int(request.form["amount"])
        except ValueError:
            error = "Amount must be a number"
            return render_template("withdraw.html", error=error)

        balance = Accounts[acc]["Balance"]

        if amount <= 500:
            error = "Amount must be greater than ₹500"
        elif amount % 100 != 0:
            error = "Amount must be in multiples of ₹100"
        elif amount >= 20000:
            error = "Per withdrawal limit is ₹20,000"
        elif amount > balance:
            error = "Insufficient balance"
        else:
            Accounts[acc]["Balance"] -= amount
            success = f"Withdrawal successful! ₹{amount} withdrawn."
    
    return render_template("withdraw.html", error=error, success=success)




@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if "account" not in session:
        return redirect(url_for("login"))

    acc = session["account"]
    error = None
    success = None

    if request.method == "POST":
        try:
            amount = int(request.form["amount"])
        except ValueError:
            error = "Amount must be a number"
            return render_template("deposit.html", error=error)

        if amount <= 500:
            error = "Deposit amount must be greater than ₹500"
        elif amount % 100 != 0:
            error = "Deposit amount must be in multiples of ₹100"
        else:
            Accounts[acc]["Balance"] += amount
            success = f"Deposit successful! ₹{amount} added."

    return render_template("deposit.html", error=error, success=success)





@app.route("/changepin", methods=["GET", "POST"])
def changepin():
    if "account" not in session:
        return redirect(url_for("login"))

    acc = session["account"]
    error = None
    success = None

    if request.method == "POST":
        old_pin = request.form["old_pin"]
        new_pin = request.form["new_pin"]

        if str(Accounts[acc]["Pin"]) != old_pin:
            error = "Old PIN is incorrect"
        elif not new_pin.isdigit() or len(new_pin) != 4:
            error = "New PIN must be 4 digits"
        else:
            Accounts[acc]["Pin"] = int(new_pin)
            success = "PIN changed successfully!"

    return render_template("changepin.html", error=error, success=success)





@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)