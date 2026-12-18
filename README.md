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
flowchart LR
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