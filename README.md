# FoodConnect

Flask web app for food donors, NGOs and administrators to coordinate surplus-food donations and distribution.

## Features
- Responsive public Home and About pages.
- Donor and NGO registration; hashed passwords and session login.
- Donors list food, expiry and quantity, then update remaining stock.
- NGOs browse available unexpired food and submit requests.
- Admins approve/reject requests, allocate matching food, view impact analytics and export distribution CSV.
- Expired food cannot be allocated; allocations cannot exceed available stock or remaining requested quantity.
- Shared JSON data storage.

## Run locally
```bash
python -m venv venv
# Windows: venv\\Scripts\\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## Create an administrator
Public sign-up intentionally allows only Donor and NGO roles. Run `python create_admin.py` and enter an admin name, email and password (10+ characters).

## Four workspaces
- `modules/donor_management.py` — donor records, search, update and history.
- `modules/food_donation_management.py` — donation creation, stock, expiry and search.
- `modules/distribution_analytics.py` — NGO requests, approval, allocation and analytics.
- `modules/reports_data.py` — JSON/CSV reporting.
- `modules/storage.py` — shared persistence used by all workspaces.

The original CLI program is not replaced by this web app. Existing legacy project directories remain intact. The app writes to `data/foodconnect_data.json`, ignored by Git.

## Before deployment
Set a long random `FOODCONNECT_SECRET`, disable Flask debug mode, use HTTPS and CSRF protection. JSON storage is suitable for a small demo; a deployed multi-user app should use a database and transaction-safe storage.
