from flask import Flask,render_template,request,redirect,url_for,session,flash

app = Flask(__name__)
app.secret_key = "myhello"

@app.route("/")
def home():
    if "username" in session:
        return render_template("index.html",r=session["username"])
    return redirect(url_for("login"))

@app.route("/login",methods=["GET","POST"])
def login():

    if "username" in session:
        return render_template("user.html")
    if request.method == "POST":
            user = request.form["nm"]
            session['username'] = user
            print(f"user {user}")
            flash("You have logged in Successfuly","success")
            return redirect(url_for("user"))

    else:
        return render_template("login.html")

@app.route("/logout")
def logout():
    if "username" in session:
        session.pop("username",None)
        flash("You have been logged out","info")
        return redirect(url_for("login"))

@app.route("/user")    
def user():
    if "username" in session:
        usr = session["username"]
        return render_template("user.html",user=usr)
    return redirect(url_for("login"))

@app.route("/new")
def test():
    return render_template("new.html")

if __name__ == "__main__":
    app.run(debug=True)