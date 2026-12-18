# FHIR Basics – My Notes

## Resource vs. Bundle
- A **resource** is one record of one type of health data. For example, a Patient resource holds the name and date of birth, and an Encounter resource holds a visit.
- A **Bundle** holds multiple resources together, like one patient's full history or a list of search results.

## Common resources
- **Patient**: name, DOB, gender, address
- **Encounter**: a visit (ER, checkup, admission)
- **Condition**: a diagnosis (ICD-10 / SNOMED codes)
- **Observation**: a lab result or vital sign, like A1C or blood pressure
- **Practitioner**: a doctor or nurse

## REST API
- GET = read, POST = create, PUT = update, DELETE = remove
- `GET /Patient?address-state=NJ` searches for **all** patients whose address is in NJ and returns them in a Bundle.

## JSON
- FHIR data is written in JSON, which works like a Python dictionary: `{ }` holds a record and `[ ]` holds a list.

## Privacy
- Only fake (synthetic) data goes on public test servers like hapi.fhir.org, because they're public and putting real patient data there would violate HIPAA.

## FHIR search results
- A search like GET /Patient?address-state=NJ returns a Bundle.
- "entry" holds the results on this page.
- "link" → "next" is the URL for the next page of results.
- "total" is how many matched in all. HAPI leaves it out by default for speed, so add &_total=accurate to get it.

## HL7 v2 basics
- A message is made of segments: MSH (header), EVN (event), PID (patient), PV1 (visit).
- | separates fields, ^ separates parts of a field.
- ADT^A01 = patient admitted / checked in.
- PID-3 = MRN, PID-5 = name, PID-7 = DOB, PID-8 = sex, PV1-2 = patient class (O = outpatient).

## HL7 v2 EXTRA NOTES

### Separators (MSH-2 = ^~\&)
- | = new field
- ^ = part of a field (component)
- ~ = another copy of the field (repeat), e.g. two phone numbers
- \ = escape character (lets you send a real | or ^ as text)
- & = a smaller part inside a component (subcomponent)

### Message types (MSH-9)
- ADT = Admit, Discharge, Transfer (patient info and movement)
- ORM^O01 = Order (e.g. "please do a chest X-ray")
- ORU^R01 = Result (e.g. the radiology report or lab result)
- SIU^S12 = Scheduling (new appointment booked)
- MDM^T02 = Medical document (e.g. a signed report)
- DFT^P03 = Charges sent to billing
- VXU^V04 = Vaccination record
- ACK = Acknowledgment ("I got your message")

### Common ADT events
- A01 = Admit (patient gets a bed)
- A02 = Transfer (moved to another room/unit)
- A03 = Discharge (patient leaves)
- A04 = Register (outpatient or ER sign-in)
- A05 = Pre-admit (scheduled for a future admit)
- A08 = Update patient info (new address, phone, etc.)
- A11 = Cancel admit
- A13 = Cancel discharge
- A40 = Merge two patient records (duplicate fix)

### Segments (the lines)
- MSH = Message header (the envelope: who, to whom, type)
- EVN = Event (what happened and when)
- PID = Patient ID (MRN, name, DOB, sex, address, phone)
- NK1 = Next of kin (emergency contact)
- PV1 = Patient visit (class, room, doctor)
- IN1 = Insurance
- GT1 = Guarantor (who pays the bill)
- AL1 = Allergy
- DG1 = Diagnosis (ICD-10 code)
- ORC = Common order (what to do with the order)
- OBR = Observation request (the exam or test ordered)
- OBX = Observation result (one result value)
- NTE = Notes and comments
- MSA = Message acknowledgment (used in ACK)
- ERR = Error details

### ORC-1 order control codes
- NW = New order
- CA = Cancel order (request)
- OC = Order canceled (confirmed)
- XO = Change order
- DC = Discontinue order
- HD = Hold order
- SC = Status changed

### PV1-2 patient class
- I = Inpatient, O = Outpatient, E = Emergency
- P = Pre-admit, R = Recurring patient, B = Obstetrics

### PID-8 sex
- F = Female, M = Male, O = Other, U = Unknown

### MSH-11 processing ID
- P = Production (real), T = Training/Test, D = Debugging

### ACK codes (MSA-1)
- AA = Application Accept (all good)
- AE = Application Error (problem with the data)
- AR = Application Reject (could not process at all)

### OBX result status (OBX-11)
- P = Preliminary, F = Final, C = Corrected

### Code systems and IDs
- MRN = Medical Record Number (patient ID at one hospital)
- NPI = National Provider Identifier (10-digit ID for every US provider)
- CPT = procedure/exam codes (71046 = chest X-ray 2 views)
- ICD-10 = diagnosis codes (R05 = cough)
- SNOMED CT = clinical terms (used by Synthea/FHIR)
- LOINC = lab test and observation codes
- RxNorm = medication codes

### Systems that send/receive messages
- EHR = Electronic Health Record (e.g. Epic, Cerner)
- RIS = Radiology Information System (orders and scheduling for imaging)
- PACS = Picture Archiving and Communication System (stores the images)
- LIS = Laboratory Information System
- DICOM = the file format and standard for medical images
- Interface engine (Mirth/OIE) = the "post office" that routes and translates messages

## HL7 v2 -> FHIR mapping (Days 11-12)

### PID -> Patient
| HL7 field | Example        | FHIR Patient field    |
|-----------|----------------|-----------------------|
| PID-3.1   | MRN123456      | identifier.value      |
| PID-5.1   | DOE            | name.family (Doe)     |
| PID-5.2   | JANE           | name.given (Jane)     |
| PID-7     | 19900215       | birthDate (1990-02-15)|
| PID-8     | F              | gender (female)       |
| PID-11    | 123 MAIN ST... | address               |
| PID-13    | (732)555-0101  | telecom (phone)       |

### PV1 -> Encounter
| HL7 field | Example        | FHIR Encounter field  |
|-----------|----------------|-----------------------|
| PV1-2     | O              | class.code (AMB)      |
| PV1-3.2   | XR1            | location (room)       |
| PV1-7     | SMITH^JOHN     | participant (doctor)  |
| PV1-19    | V0001          | identifier (visit #)  |

### Code maps
- Sex: F = female, M = male, O = other, U = unknown
- Visit class: I = IMP (inpatient), O = AMB (outpatient), E = EMER (emergency)

### Key ideas
- FHIR stores codes, not plain words, so every system reads them the same way.
- Encounter.subject = "Patient/mrn123456" links the visit back to the patient.
- R4B in fhir.resources is a minor update to R4; for Patient and Encounter it matches what the HAPI R4 server accepts.