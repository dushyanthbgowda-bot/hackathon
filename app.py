import os
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from modules.storage import load_data, save_data
from modules import donor_management as donors, food_donation_management as food, distribution_analytics as dist, reports_data as reports

app = Flask(__name__)
app.secret_key = os.environ.get("FOODCONNECT_SECRET", "replace-this-secret-before-deployment")

def user(): return session.get("user")
def guard(*roles):
    if not user():
        flash("Please log in first.", "warning")
        return redirect(url_for("login"))
    if roles and user()["role"] not in roles:
        flash("You do not have permission to do that.", "error")
        return redirect(url_for("dashboard"))
    return None

@app.context_processor
def globals_for_templates(): return {"today_iso": date.today().isoformat(), "user": user()}

@app.route("/")
def home():
    data=load_data()
    stats={"donors":len(data["donors"]), "donations":len(data["donations"]), "distributed":sum(int(x["quantity"]) for x in data["distributions"])}
    return render_template("index.html", stats=stats)

@app.route("/about")
def about(): return render_template("about.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower()
        password=request.form.get("password",""); role=request.form.get("role",""); location=request.form.get("location","").strip()
        if not name or not email or len(password)<8 or role not in ("donor","ngo"):
            flash("Complete all required fields. Password must be at least 8 characters.", "error")
        else:
            data=load_data()
            if any(x.get("email")==email for x in data["users"]): flash("That email is already registered.", "error")
            else:
                uid=f"U{len(data['users'])+1:04d}"
                account={"user_id":uid,"name":name,"email":email,"password_hash":generate_password_hash(password),"role":role,"location":location}
                data["users"].append(account)
                if role=="donor": data["donors"].append({"donor_id":uid,"name":name,"contact":"","location":location,"email":email,"registered_on":date.today().isoformat()})
                else: data["ngos"].append({"ngo_id":uid,"name":name,"email":email,"location":location})
                save_data(data); session["user"]={k:account[k] for k in ("user_id","name","email","role","location")}
                flash("Account created successfully!", "success"); return redirect(url_for("dashboard"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form.get("email","").strip().lower(); password=request.form.get("password","")
        account=next((x for x in load_data()["users"] if x.get("email")==email),None)
        if account and check_password_hash(account["password_hash"],password):
            session["user"]={k:account[k] for k in ("user_id","name","email","role","location")}
            flash("Welcome back!", "success"); return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout(): session.clear(); flash("You have been logged out.", "success"); return redirect(url_for("home"))

@app.route("/dashboard")
def dashboard():
    denied=guard()
    if denied:return denied
    data=load_data(); u=user()
    if u["role"]=="donor":
        mine=[d for d in data["donations"] if d["donor_id"]==u["user_id"]]
        return render_template("dashboard.html", data=data, mine=mine)
    if u["role"]=="ngo":
        mine=[r for r in data["requests"] if r.get("ngo_id")==u["user_id"]]
        return render_template("dashboard.html", data=data, mine=mine)
    return render_template("dashboard.html", data=data, stats=dist.analytics(data))

@app.route("/donations")
def donations_page():
    denied=guard("ngo","admin")
    if denied:return denied
    data=load_data()
    return render_template("dashboard.html", data=data, available=[d for d in data["donations"] if food.is_available(d)], page="donations")

@app.route("/donations/add", methods=["POST"])
def add_donation():
    denied=guard("donor")
    if denied:return denied
    data=load_data(); ok,msg=food.add_donation(data,user(),request.form); flash(msg,"success" if ok else "error")
    if ok:save_data(data)
    return redirect(url_for("dashboard"))

@app.route("/donations/<donation_id>/update", methods=["POST"])
def update_donation(donation_id):
    denied=guard("donor","admin")
    if denied:return denied
    data=load_data(); ok,msg=food.update_quantity(data,donation_id,request.form.get("quantity"),user()); flash(msg,"success" if ok else "error")
    if ok:save_data(data)
    return redirect(url_for("dashboard"))

@app.route("/requests/add", methods=["POST"])
def add_request():
    denied=guard("ngo")
    if denied:return denied
    data=load_data(); ok,msg=dist.create_request(data,user(),request.form); flash(msg,"success" if ok else "error")
    if ok:save_data(data)
    return redirect(url_for("dashboard"))

@app.route("/requests/<request_id>/decision", methods=["POST"])
def decide_request(request_id):
    denied=guard("admin")
    if denied:return denied
    data=load_data(); ok,msg=dist.set_request_status(data,request_id,request.form.get("status")); flash(msg,"success" if ok else "error")
    if ok:save_data(data)
    return redirect(url_for("dashboard"))

@app.route("/distribute", methods=["POST"])
def distribute():
    denied=guard("admin")
    if denied:return denied
    data=load_data(); ok,msg=dist.allocate(data,request.form); flash(msg,"success" if ok else "error")
    if ok:save_data(data)
    return redirect(url_for("dashboard"))

@app.route("/reports/export")
def export_report():
    denied=guard("admin")
    if denied:return denied
    return reports.csv_report(load_data())

@app.errorhandler(404)
def missing(_): return render_template("error.html",code=404,message="We couldn't find that page."),404

if __name__=="__main__": app.run(debug=os.environ.get("FLASK_DEBUG")=="1")
