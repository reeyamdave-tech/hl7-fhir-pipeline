"""Read patients and their conditions from a FHIR server into a CSV."""
import csv
import requests

BASE = "https://hapi.fhir.org/baseR4"

with open ("output/patient_ids.txt") as f:
    ids = f.read().split()

rows = []
for pid in ids:
    patient = requests.get(f"{BASE}/Patient/{pid}", timeout=60).json()
    conditions = requests.get(f"{BASE}/Condition", params={"patient": pid, "_count":100}, timeout=60).json()
    names = [e["resource"]["code"]["coding"][0].get("display", "") for e in conditions.get("entry", [])]
    rows.append({
        "fhir_id": pid,
        "last_name": patient["name"][0]["family"],
        "gender": patient.get("gender", ""),
        "birth_date": patient.get("birthDate", ""),
        "city": patient.get("address", [{}])[0].get("city", ""),
        "condition_count": len(names),
        "conditions": "; ".join(sorted(set(names))),
    })
    print("GOT", pid)

with open ("output/patients.csv", "w", newline= "", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print("Saved output/patients.csv")                     