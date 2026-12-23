from getpass import getpass
from werkzeug.security import generate_password_hash
from modules.storage import load_data,save_data

data=load_data(); email=input("Admin email: ").strip().lower(); name=input("Admin name: ").strip(); password=getpass("Password (minimum 10 characters): ")
if not email or not name or len(password)<10: raise SystemExit("Enter a name/email and password of at least 10 characters.")
if any(u.get("email")==email for u in data["users"]): raise SystemExit("That email already exists.")
data["users"].append({"user_id":"ADMIN001","name":name,"email":email,"password_hash":generate_password_hash(password),"role":"admin","location":"Bengaluru"})
save_data(data); print("Admin account created. Log in at /login.")
