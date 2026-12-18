# HL7 v2 → FHIR Integration Pipeline

A hands-on healthcare integration project that takes **HL7 v2 ADT messages**, validates them, converts them into **FHIR R4 Patient** resources, and sends them to a live FHIR server. Built two ways: in **Python**, and as a channel in **Open Integration Engine** (the open-source fork of Mirth Connect).

> All data is synthetic (Synthea and hand-made samples). No real patient information.

## ✨ Highlights
- **Interface engine channel** (OIE 4.7.0): File Reader → JavaScript transformer → 3 destinations (HL7 copy, FHIR JSON file, HTTP PUT to a FHIR server)
- **Message routing:** destination filters on MSH-9 so only A01/A04 events create FHIR resources; A08 updates are filtered
- **Validation:** rejects messages with a missing MRN (PID-3) or an impossible birth date (PID-7), with clear error messages
- **Reliability:** queue on failure, so messages wait and retry during a server outage instead of being lost
- **Python pipeline:** parse HL7 with `hl7apy`, build FHIR with `fhir.resources`, upload to the public HAPI FHIR server, generate HL7 ACKs (AA/AE)
- **Synthetic data:** Synthea New Jersey patients loaded into HAPI and pulled back into a CSV

## 🔄 How it works
```mermaid
flowchart TD
    A[HL7 v2 file<br/>ADT A01 / A04 / A08] --> B[OIE File Reader]
    B --> C{Transformer<br/>validate + build FHIR}
    C -- invalid --> X[ERROR<br/>logged for review]
    C --> D[Destination 1<br/>HL7 copy]
    C --> E{Filter<br/>A01 or A04?}
    E -- yes --> F[FHIR_File<br/>Patient JSON]
    E -- yes --> G[FHIR_Server<br/>HTTP PUT to HAPI R4]
    E -- no --> H[Filtered]
```

## 🧰 Tech stack
| Area | Tools |
|---|---|
| Standards | HL7 v2.5 (ADT), FHIR R4, DICOM basics |
| Interface engine | Open Integration Engine 4.7.0 (Mirth Connect fork), JavaScript |
| Python | hl7apy, fhir.resources, requests, pydicom |
| FHIR server | HAPI FHIR public test server (R4) |
| Test data | Synthea (synthetic NJ patients) |
| Tools | Git, GitHub, VS Code, PowerShell |

## 📨 Inbound messages
| Item | Value |
|---|---|
| Standard | HL7 v2.5 |
| Message type | ADT (Admit, Discharge, Transfer) |
| Segments used | MSH, EVN, PID, PV1 |
| Transport (demo) | File drop to a watched folder (`*.hl7`) |
| Sample files | `samples/` (valid A01, A08, plus bad test messages) |

### Event routing
| Event (MSH-9.2) | Meaning | HL7 copy | FHIR file | FHIR server |
|---|---|---|---|---|
| A01 | Admit | ✅ | ✅ | ✅ |
| A04 | Register outpatient | ✅ | ✅ | ✅ |
| A08 | Update patient info | ✅ | ❌ filtered | ❌ filtered |

## 🗺️ Field mapping: HL7 PID → FHIR Patient
| HL7 field | Description | FHIR Patient element | Notes |
|---|---|---|---|
| PID-3.1 | Patient ID (MRN) | `identifier[0].value` | Also builds the resource id: `oie-` + MRN (lowercase) |
| PID-5.1 | Last name | `name[0].family` | |
| PID-5.2 | First name | `name[0].given[0]` | |
| PID-7 | Date of birth | `birthDate` | `YYYYMMDD` → `YYYY-MM-DD` |
| PID-8 | Sex | `gender` | F→female, M→male, O→other, U/blank→unknown |
| PID-11.1 | Street | `address[0].line[0]` | |
| PID-11.3 | City | `address[0].city` | |
| PID-11.4 | State | `address[0].state` | |
| PID-11.5 | ZIP | `address[0].postalCode` | |
| PID-13 | Home phone | `telecom[0].value` | `system` = phone |

The Python version (`scripts/hl7_to_fhir.py`) also maps **PV1 → FHIR Encounter** (patient class, location, attending doctor, visit number). Full notes in `docs/notes.md`.

Note: the Python version converts names to title case (DOE → Doe); the OIE channel keeps them as sent (DOE).

## 🛡️ Error handling
| Problem | Example | What happens |
|---|---|---|
| Missing MRN | PID-3 empty | Transformer rejects the message → **ERROR** with "Missing MRN in PID-3" |
| Impossible birth date | `19721330` (month 13) | Strict date check rejects it → **ERROR** with "Invalid birth date in PID-7" |
| Event not needed for FHIR | ADT^A08 | Filtered from FHIR destinations; HL7 copy still saved |
| FHIR server down | Network or server outage | Message is **queued** and retried automatically; nothing is lost |
| Python validation | `scripts/check_messages.py` | Returns an HL7 **ACK**: `AA` (accepted) or `AE` (error) |

**Why the guards matter:** without them, a missing MRN was accepted by the server as a patient with id `oie-`, and month 13 silently became January of the next year. Both looked "successful." The guards turn silent bad data into visible errors an analyst can fix.

## 📸 Screenshots
**OIE Dashboard:** messages received, filtered, sent, and errored per destination

![OIE dashboard](docs/images/dashboard.png)

**Error log:** a bad message rejected by the validation guard, with the exact line and reason

![OIE error log](docs/images/error_log.png)

## 🧪 Sample input → output
**Input** (`samples/adt_a01.hl7`):
```
MSH|^~\&|RIS|IMAGING_NJ|EHR|HOSPITAL|20261216143000||ADT^A01^ADT_A01|MSG00001|P|2.5
EVN|A01|20261216143000
PID|1||MRN123456^^^IMG^MR||DOE^JANE^A||19900215|F|||123 MAIN ST^^EDISON^NJ^08817^USA||(732)555-0101|||S
PV1|1|O|RAD^XR1^01^EDISON_IMAGING||||1234567890^SMITH^JOHN^^^DR|||RAD|||||||||V0001
```
**Output** (FHIR Patient written by OIE):
```json
{
  "resourceType": "Patient",
  "id": "oie-mrn123456",
  "identifier": [{ "system": "urn:example:mrn", "value": "MRN123456" }],
  "name": [{ "family": "DOE", "given": ["JANE"] }],
  "gender": "female",
  "birthDate": "1990-02-15",
  "address": [{ "line": ["123 MAIN ST"], "city": "EDISON", "state": "NJ", "postalCode": "08817" }],
  "telecom": [{ "system": "phone", "value": "(732)555-0101" }]
}
```

## ▶️ How to run it
### Python scripts
```
git clone https://github.com/reeyamdave-tech/hl7-fhir-pipeline.git
cd hl7-fhir-pipeline
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/read_hl7.py        # print key HL7 fields
python scripts/hl7_to_fhir.py     # HL7 -> FHIR Patient JSON
python scripts/send_to_fhir.py    # upload to the public HAPI FHIR server
python scripts/check_messages.py  # validate samples, write HL7 ACKs
python scripts/read_dicom.py      # read tags from a sample DICOM file
```
### OIE channel
1. Install **Open Integration Engine 4.7.0** and the Administrator launcher
2. Create folders: `C:\oie\hl7_in`, `C:\oie\hl7_out`, `C:\oie\hl7_done`, `C:\oie\fhir_out`
3. In the Administrator: **Channels → Import Channel** → `oie/ADT_File_In.xml`
4. **Deploy**, then copy any file from `samples/` into `C:\oie\hl7_in`
5. Watch the **Dashboard** and check `C:\oie\fhir_out` for the FHIR JSON

## 📁 Repo structure
```
docs/       notes, HL7/FHIR mapping, screenshots
oie/        exported OIE channel (ADT_File_In.xml)
samples/    HL7 test messages (valid and intentionally broken)
scripts/    Python scripts
```