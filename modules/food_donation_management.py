from datetime import date,datetime
def is_available(d):return int(d.get("quantity",0))>0 and d.get("expiry_date","")>=date.today().isoformat()
def add_donation(data,user,form):
    fields=("food_name","food_type","quantity","unit","expiry_date")
    if any(not form.get(k,"").strip() for k in fields):return False,"Complete every field."
    try:q=int(form["quantity"]); exp=datetime.strptime(form["expiry_date"],"%Y-%m-%d").date()
    except ValueError:return False,"Enter a valid quantity and expiry date."
    if q<=0:return False,"Quantity must be greater than zero."
    if exp<date.today():return False,"Expired food cannot be listed."
    if not any(d.get("donor_id")==user["user_id"] for d in data["donors"]):return False,"Donor profile not found."
    did=f"F{len(data['donations'])+1:04d}"
    data["donations"].append({"donation_id":did,"donor_id":user["user_id"],"donor_name":user["name"],"food_name":form["food_name"].strip(),"food_type":form["food_type"].strip(),"quantity":q,"original_quantity":q,"unit":form["unit"].strip(),"expiry_date":exp.isoformat(),"donated_on":date.today().isoformat()})
    return True,f"Donation {did} listed."
def update_quantity(data,did,value,user):
    d=next((x for x in data["donations"] if x.get("donation_id")==did),None)
    if not d:return False,"Donation not found."
    if user["role"]!="admin" and d.get("donor_id")!=user["user_id"]:return False,"You can only update your own donation."
    if not is_available(d):return False,"Expired or unavailable donation cannot be edited."
    try:q=int(value)
    except (ValueError,TypeError):return False,"Enter a whole number."
    if q<0:return False,"Quantity cannot be negative."
    sent=sum(int(t["quantity"]) for t in data["distributions"] if t.get("donation_id")==did)
    d["quantity"]=q;d["original_quantity"]=q+sent
    return True,"Available quantity updated."
def search_donations(data,term):
    q=term.casefold()
    return [d for d in data["donations"] if q in d.get("donation_id","").casefold() or q in d.get("food_name","").casefold() or q in d.get("food_type","").casefold()]
def nearing_expiry(data,days=3):
    today=date.today()
    return [d for d in data["donations"] if 0<=(datetime.strptime(d["expiry_date"],"%Y-%m-%d").date()-today).days<=days and int(d["quantity"])>0]
def status(d):
    if d.get("expiry_date","")<date.today().isoformat():return "Expired"
    return "Available" if int(d.get("quantity",0))>0 else "Fully distributed"
