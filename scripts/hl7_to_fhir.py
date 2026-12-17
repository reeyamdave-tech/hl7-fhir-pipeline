"""Convert an HL7 v2 ADT message into a FHIR R4 Patient and Encounter"""
from datetime import datetime 

# hl7apy reads HL7, fhir.resources builds valid FHIR (R4B = the R4 version)
from hl7apy.parser import parse_message
from fhir.resources.R4B.patient import Patient 
from fhir.resources.R4B.encounter import Encounter

# HL7 uses letters for sex, FHIR uses full words
GENDER_MAP = {"F": "female", "M": "male", "O": "other", "U": "unknown"}
# PV1-2 patient class -> FHIR visit class code
CLASS_MAP = {"I": "IMP", "O": "AMB", "E": "EMER"}

def read_message(path):
    # HL7 segments must end with \r, not a normal new line
    with open(path) as f:
        text = f.read().strip().replace("\r\n", "\r").replace("\n", "\r")
    return parse_message(text, find_groups=False)

def get(segment, field, part=1):
    """Grab one piece of a field. get(pid, 5, 1) = PID-5.1 = last name."""
    raw = getattr(segment, f"{segment.name.lower()}_{field}")
    if len(raw) == 0:
        return ""
    parts = raw[0].to_er7().split("^")
    return parts[part - 1] if len(parts) >= part else ""

def hl7_date(value):
    # HL7: 19900215 -> FHIR: 1990-02-15
    return datetime.strptime(value[:8], "%Y%m%d").date().isoformat()

def build_patient(msg):
    pid = msg.pid
    mrn = get(pid, 3, 1)
    return Patient(
        id=mrn.lower(),
        identifier=[{"system": "urn:example:mrn", "value": mrn}],
        name=[{"family": get(pid, 5, 1).title(),        # PID-5.1 last name
              "given": [get(pid, 5, 2).title()]}],      # PID-5.2 first name
        gender=GENDER_MAP.get(get(pid, 8), "unknown"),  # PID-8 sex
        birthDate=hl7_date(get(pid, 7)),                # PID-7 DOB
        address=[{
            "line": [get(pid, 11, 1)],                  # PID-11 address
            "city": get(pid, 11, 3),                        
            "state": get(pid, 11, 4),
            "postalCode": get(pid, 11, 5),
        }],
        telecom=[{"system": "phone", "value": get(pid, 13)}],   # PID-13 phone
    )

def build_encounter(msg, patient_id):
    pv1 = msg.pv1
    doctor = "Dr. " + get(pv1, 7, 3).title() + " " + get(pv1, 7, 2).title()
    return Encounter(
        status="in-progress",
        class_fhir={"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                    "code": CLASS_MAP.get(get(pv1, 2), "AMB")},  # PV1-2 class
        subject={"reference": f"Patient/{patient_id}"},          # link to the patient
        identifier=[{"value": get(pv1, 19)}],                    # PV1-19 visit number
        location=[{"location": {"display": get(pv1, 3, 2)}}],    # PV1-3.2 room
        participant=[{"individual": {"display": doctor}}],       # PV1-7 doctor
    )

msg = read_message("samples/adt_a01.hl7")
patient = build_patient(msg)
encounter = build_encounter(msg, patient.id)

with open("output/patient.json", "w") as f:
    f.write(patient.model_dump_json(indent=2, exclude_none=True))
with open("output/encounter.json", "w") as f:
    f.write(encounter.model_dump_json(indent=2, exclude_none=True))
print("Wrote output/patient.json and output/encounter.json")