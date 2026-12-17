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