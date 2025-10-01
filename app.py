from flask import Flask, render_template, redirect, url_for, request, session, flash
from models import db, User, Task
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config.from_object("config.Config")
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("tasks"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            return redirect(url_for("tasks"))
        else:
            flash("Invalid username or password")
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        if User.query.filter_by(username=username).first():
            flash("Username already exists")
            return redirect(url_for("signup"))
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash("Account created, please login")
        return redirect(url_for("login"))
    return render_template("signup.html")

@app.route("/tasks", methods=["GET", "POST"])
def tasks():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user_id = session["user_id"]

    if request.method == "POST":
        task_content = request.form["task"]
        new_task = Task(content=task_content, user_id=user_id)
        db.session.add(new_task)
        db.session.commit()
        return redirect(url_for("tasks"))

    tasks = Task.query.filter_by(user_id=user_id).all()
    return render_template("tasks.html", tasks=tasks)

@app.route("/complete/<int:task_id>")
def complete(task_id):
    task = Task.query.get(task_id)
    task.completed = True
    db.session.commit()
    return redirect(url_for("tasks"))

@app.route("/delete/<int:task_id>")
def delete(task_id):
    task = Task.query.get(task_id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("tasks"))

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
