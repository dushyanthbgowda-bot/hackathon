from datetime import date
def get_donor(data,donor_id): return next((d for d in data["donors"] if d.get("donor_id")==donor_id),None)
def list_donors(data): return list(data["donors"])
def search_donors(data,keyword):
    q=keyword.strip().lower()
    return [d for d in data["donors"] if q in d.get("donor_id","").lower() or q in d.get("name","").lower() or q in d.get("location","").lower()]
def update_donor(data,donor_id,fields):
    d=get_donor(data,donor_id)
    if not d:return False,"Donor not found."
    for k in ("name","contact","location"):
        if fields.get(k,"").strip():d[k]=fields[k].strip()
    return True,"Donor details updated."
def delete_donor(data,donor_id):
    d=get_donor(data,donor_id)
    if not d:return False,"Donor not found."
    if any(x.get("donor_id")==donor_id for x in data["donations"]):return False,"Donor has donation records and cannot be deleted."
    data["donors"].remove(d); data["users"]=[u for u in data["users"] if u.get("user_id")!=donor_id]
    return True,"Donor deleted."
def donation_history(data,donor_id):return [d for d in data["donations"] if d.get("donor_id")==donor_id]
