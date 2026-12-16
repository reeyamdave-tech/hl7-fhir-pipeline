"""Upload Synthea FHIR bunbles to a FHIR server and save the new Patient IDs."""
import glob
import json
import requests

BASE = "https://hapi.fhir.org/baseR4"

cache = {}

def resolve(ref):
    """Turn 'Practitioner?identifier=...' into 'Practitioner/<id>'."""
    if ref not in cache:
        r = requests.get(f"{BASE}/{ref}", timeout=60)
        r.raise_for_status()
        res = r.json()["entry"][0]['resource']
        cache[ref] = f'{res["resourceType"]}/{res["id"]}'
    return cache[ref]

def fix_refs(obj):
    """Walk through the whole Bundle and fix every search-style reference."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == "reference" and isinstance(value,str) and "?" in value:
                obj[key] = resolve(value)
            else:
                fix_refs(value)
    elif isinstance(obj, list):
        for item in obj:
            fix_refs(item)

def upload(path):
    with open(path, encoding="utf-8") as f:
        bundle = json.load(f)
    fix_refs(bundle)
    r = requests.post(BASE, json=bundle, timeout=300)
    print(r.status_code, path)
    if r.status_code >= 400:
        print(r.text[:2000])
    r.raise_for_status()
    return r.json()

# Hospitals and doctors first, because patient files point to them
for path in glob.glob("output/fhir/hospitalInformation*.json") + glob.glob("output/fhir/practitionerInformation*.json"):
    upload(path)

patient_ids =[]
for path in glob.glob("output/fhir/*.json"):
    if "Information" in path:
        continue
    try:
        result = upload(path)
    except requests.HTTPError:
        print("Skipped (server rejected it):", path)
        continue
    for entry in result["entry"]:
        location = entry["response"]["location"]
        if location.startswith("Patient/"):
            patient_ids.append(location.split("/")[1])

with open("output/patient_ids.txt", "w") as f:
    f.write("\n".join(patient_ids))
print("Uploaded", len(patient_ids), "patients")
