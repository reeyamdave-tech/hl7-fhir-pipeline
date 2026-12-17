"""Check every HL7 message in samples/ and send back an ACK (AA = accepted, AE = error)."""
import glob
from datetime import datetime

from hl7apy.parser import parse_message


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


def find_problems(msg):
    """Return a list of problems. An empty list means the message is good."""
    problems = []
    pid = msg.pid

    if get(pid, 3, 1) == "":                       # PID-3 MRN is required
        problems.append("PID-3 MRN is missing")
    if get(pid, 5, 1) == "":                       # PID-5 last name is required
        problems.append("PID-5 last name is missing")

    dob = get(pid, 7)                              # PID-7 must be a real date
    try:
        datetime.strptime(dob[:8], "%Y%m%d")
    except ValueError:
        problems.append(f"PID-7 date of birth '{dob}' is not a real date")

    return problems


def make_ack(msg, problems):
    """Build the ACK reply. AA = Application Accept, AE = Application Error."""
    code = "AE" if problems else "AA"
    text = "; ".join(problems) if problems else "Message accepted"
    now = datetime.now().strftime("%Y%m%d%H%M%S")
    control_id = get(msg.msh, 10)                  # MSH-10 = the message's tracking number
    sender = get(msg.msh, 3)                       # we reply TO whoever sent it
    event = get(msg.msh, 9, 2)                     # e.g. A01

    msh = f"MSH|^~\\&|EHR|HOSPITAL|{sender}|IMAGING_NJ|{now}||ACK^{event}|ACK{control_id}|P|2.5"
    msa = f"MSA|{code}|{control_id}|{text}"
    return msh + "\n" + msa


for path in sorted(glob.glob("samples/*.hl7")):
    msg = read_message(path)
    problems = find_problems(msg)
    print("==", path)
    print(make_ack(msg, problems))
    print()