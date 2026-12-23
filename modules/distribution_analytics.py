from datetime import date,datetime
from collections import defaultdict
def create_request(data,user,form):
    name=form.get("food_name","").strip();unit=form.get("unit","").strip()
    try:q=int(form.get("quantity",""))
    except ValueError:return False,"Enter a valid quantity."
    if not name or not unit or q<=0:return False,"Food, unit and a positive quantity are required."
    rid=f"R{len(data['requests'])+1:04d}"
    data["requests"].append({"request_id":rid,"ngo_id":user["user_id"],"ngo_name":user["name"],"contact_person":user["name"],"contact":"","food_name":name,"quantity_requested":q,"quantity_fulfilled":0,"unit":unit,"status":"Pending","created_on":date.today().isoformat()})
    return True,f"Request {rid} submitted."
def set_request_status(data,rid,status):
    r=next((x for x in data["requests"] if x.get("request_id")==rid),None)
    if not r:return False,"Request not found."
    if status not in ("Approved","Rejected","Pending"):return False,"Invalid status."
    if status=="Rejected" and r.get("quantity_fulfilled",0):return False,"Partially fulfilled request cannot be rejected."
    r["status"]=status;return True,f"Request marked {status}."
def allocate(data,form):
    r=next((x for x in data["requests"] if x.get("request_id")==form.get("request_id")),None)
    d=next((x for x in data["donations"] if x.get("donation_id")==form.get("donation_id")),None)
    if not r or not d:return False,"Choose a valid request and donation."
    if r["status"] not in ("Approved","Partially fulfilled"):return False,"Approve the request first."
    if d["food_name"].casefold()!=r["food_name"].casefold() or d["unit"].casefold()!=r["unit"].casefold():return False,"Food and unit must match."
    if d["expiry_date"]<date.today().isoformat():return False,"Expired food cannot be distributed."
    try:q=int(form.get("quantity",""))
    except ValueError:return False,"Enter a valid quantity."
    remaining=int(r["quantity_requested"])-int(r["quantity_fulfilled"])
    if q<=0 or q>min(int(d["quantity"]),remaining):return False,"Quantity exceeds available stock or request."
    d["quantity"]-=q;r["quantity_fulfilled"]+=q
    r["status"]="Fulfilled" if r["quantity_fulfilled"]>=r["quantity_requested"] else "Partially fulfilled"
    data["distributions"].append({"transaction_id":"T"+datetime.now().strftime("%Y%m%d%H%M%S%f"),"request_id":r["request_id"],"donation_id":d["donation_id"],"ngo_id":r.get("ngo_id"),"ngo_name":r["ngo_name"],"food_name":d["food_name"],"donor_id":d["donor_id"],"donor_name":d["donor_name"],"quantity":q,"unit":d["unit"],"date":date.today().isoformat()})
    return True,"Food distribution recorded."
def analytics(data):
    today=date.today().isoformat(); donated=sum(int(d.get("original_quantity",d["quantity"])) for d in data["donations"]); sent=sum(int(t["quantity"]) for t in data["distributions"])
    totals=defaultdict(int)
    for d in data["donations"]:totals[d["donor_name"]]+=int(d.get("original_quantity",d["quantity"]))
    expiring=[d for d in data["donations"] if 0<=(datetime.strptime(d["expiry_date"],"%Y-%m-%d").date()-date.today()).days<=3 and int(d["quantity"])>0]
    return {"donated":donated,"distributed":sent,"available":sum(int(d["quantity"]) for d in data["donations"] if d["expiry_date"]>=today),"percentage":round(sent/donated*100,1) if donated else 0,"top_donors":sorted(totals.items(),key=lambda x:x[1],reverse=True)[:3],"expiring":expiring}
def list_requests(data):return list(data["requests"])
def distribution_history(data):return list(data["distributions"])
