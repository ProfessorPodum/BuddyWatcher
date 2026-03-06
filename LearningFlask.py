from flask import Flask, redirect, url_for, render_template, request, session
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.secret_key = os.environ.get("SECRET_KEY")

db = SQLAlchemy(app)

class Users(db.Model):
    __tablename__ = 'Visitors'
    id = db.Column(db.Integer, primary_key=True)  # every table needs a primary key!
    name = db.Column(db.String, nullable=False)
    number_of_visits = db.Column(db.Integer, default=1)
    date_last_visited = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return '<Name %r>' % self.name

@app.route("/login", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        session["username"] = request.form["username"]
        username = request.form["username"]

        # Check if user has visited before
        existing_user = Users.query.filter_by(name=username).first()

        if existing_user:
            # They've been here before, updates their visit count
            existing_user.number_of_visits += 1
            existing_user.date_last_visited = datetime.utcnow()
        else:
            # First time visitor, gets added to database
            new_user = Users(name=username, number_of_visits=1)
            db.session.add(new_user)

        db.session.commit()
        return redirect(url_for("dashboard"))
    # Query recent visitors everytime the home page loads
    recent_visitors = Users.query.order_by(Users.number_of_visits.desc()).limit(5).all()
    return render_template("index.html", recent_visitors=recent_visitors)

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("home"))
    username = session["username"]
    recent_visitors = Users.query.order_by(Users.number_of_visits.desc()).limit(5).all()
    return render_template("dashboard.html", username=username, recent_visitors=recent_visitors)

@app.route("/test")
def test():
    return render_template("test.html", test_message="Yes this Test is working")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)