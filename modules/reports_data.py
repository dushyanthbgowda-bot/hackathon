"""Reporting and export helpers shared by the reporting workspace."""
import csv, io, json
from flask import Response

def export_json(data):
    return json.dumps(data, indent=2, ensure_ascii=False)

def csv_report(data):
    fields = ["transaction_id", "date", "request_id", "ngo_name", "donation_id", "food_name", "donor_name", "quantity", "unit"]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for row in data["distributions"]:
        writer.writerow({key: row.get(key, "") for key in fields})
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=foodconnect-distribution-report.csv"})
