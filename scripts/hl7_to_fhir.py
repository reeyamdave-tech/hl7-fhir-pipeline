"""Convert an HL7 v2 ADT message into a FHIR R4 Patient"""
from datetime import datetime 

# hl7apy reads HL7, fhir.resources builds valid FHIR
from hl7apy.parser import parse_message
from fhir.resources.patient import Patient 

# HL7 uses letters for sex, FHIR uses full words
GENDER_MAP = {"F": "female", "M": "male", "O": "other", "U": "unknown"}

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

msg = read_message("samples/adt_a01.hl7")
patient = build_patient(msg)

with open("output/patient.json", "w") as f:
    f.write(patient.model_dump_json(indent=2, exclude_none=True))
print("Wrote output/patient.json")