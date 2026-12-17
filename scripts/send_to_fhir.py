"""Send the converted Patient and Encounter to the FHIR server."""
import requests

BASE = "https://hapi.fhir.org/baseR4"
HEADERS = {"Content-Type": "application/fhir+json"}  # "this is FHIR JSON"

# 1. Patient: PUT = "save it with MY id" (creates it, or updates it if it exists)
with open("output/patient.json") as f:
    patient_json = f.read()

r = requests.put(f"{BASE}/Patient/mrn123456", data=patient_json, headers=HEADERS, timeout=60)
print("Patient:  ", r.status_code)

# 2. Encounter: POST = "save it and YOU pick the id"
with open("output/encounter.json") as f:
    encounter_json = f.read()

r = requests.post(f"{BASE}/Encounter", data=encounter_json, headers=HEADERS, timeout=60)
print("Encounter:", r.status_code)
print("Encounter id:", r.json().get("id"))