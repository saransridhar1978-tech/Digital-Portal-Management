from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "dev-secret-key"

# Simple in-memory datastore (replace with DB for production)
entries = []
next_id = 1

# Hardcoded user for demo purposes
USER = {"username": "admin", "password": "password"}

def login_required(fn):
	from functools import wraps

	@wraps(fn)
	def wrapper(*args, **kwargs):
		if not session.get("user"):
			return redirect(url_for("login"))
		return fn(*args, **kwargs)

	return wrapper


@app.route("/")
def index():
	if session.get("user"):
		return redirect(url_for("dashboard"))
	return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
	if request.method == "POST":
		u = request.form.get("username")
		p = request.form.get("password")
		if u == USER["username"] and p == USER["password"]:
			session["user"] = u
			flash("Logged in", "success")
			return redirect(url_for("dashboard"))
		flash("Invalid credentials", "danger")
	return render_template("login.html")


@app.route("/logout")
def logout():
	session.pop("user", None)
	flash("Logged out", "info")
	return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
	return render_template("dashboard.html", entries=entries)


@app.route("/entries", methods=["POST"])
@login_required
def create_entry():
	global next_id
	title = request.form.get("title", "Untitled")
	content = request.form.get("content", "")
	entries.append({"id": next_id, "title": title, "content": content})
	next_id += 1
	flash("Entry created", "success")
	return redirect(url_for("dashboard"))


@app.route("/entries/<int:eid>/edit", methods=["GET", "POST"])
@login_required
def edit_entry(eid):
	entry = next((e for e in entries if e["id"] == eid), None)
	if not entry:
		flash("Not found", "danger")
		return redirect(url_for("dashboard"))
	if request.method == "POST":
		entry["title"] = request.form.get("title", entry["title"])
		entry["content"] = request.form.get("content", entry["content"])
		flash("Entry updated", "success")
		return redirect(url_for("dashboard"))
	return render_template("edit_entry.html", entry=entry)


@app.route("/entries/<int:eid>/delete", methods=["POST"])
@login_required
def delete_entry(eid):
	global entries
	entries = [e for e in entries if e["id"] != eid]
	flash("Entry deleted", "info")
	return redirect(url_for("dashboard"))


if __name__ == "__main__":
	app.run(debug=True)
