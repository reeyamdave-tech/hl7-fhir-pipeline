"""Read an HL7 v2 message and print the key details."""
# hl7apy knows HL7's rules, so it can split a message into segments and fields
from hl7apy.parser import parse_message

# Open the sample message.
# HL7 segments must end with a carriage return (\r), not a normal new line,
# so we swap them before parsing.
with open("samples/adt_a01.hl7") as f:
    text = f.read().strip().replace("\r\n", "\r").replace("\n", "\r")

# Turn the raw text into a message object we can navigate
msg = parse_message(text, find_groups=False)

pid = msg.pid  # PID = patient ID segment
pv1 = msg.pv1  # PV1 = patient visit segment

# Pull out key fields. to_er7() turns each one back into plain text.
print("Message type:", msg.msh.msh_9.to_er7())       # MSH-9 message type (ADT^A01 = admit)
print("Sent from:   ", msg.msh.msh_3.to_er7())       # MSH-3 sending system
print("MRN:         ", pid.pid_3.cx_1.to_er7())      # PID-3.1 MRN (CX = ID field)
print("Last name:   ", pid.pid_5.xpn_1.to_er7())     # PID-5.1 last name (XPN = person name)
print("First name:  ", pid.pid_5.xpn_2.to_er7())     # PID-5.2 first name
print("DOB:         ", pid.pid_7.to_er7())           # PID-7 date of birth (YYYYMMDD)
print("Sex:         ", pid.pid_8.to_er7())           # PID-8 sex (F/M/O/U)
print("City:        ", pid.pid_11.xad_3.to_er7())    # PID-11.3 city (XAD = address)
print("Visit class: ", pv1.pv1_2.to_er7())           # PV1-2 patient class (O = outpatient)