from pydicom import dcmread
from pydicom.data import get_testdata_file

# a sample CT scan that comes with pydicom
path = get_testdata_file("CT_small.dcm")
ds = dcmread(path)

print("Patient Name:", ds.PatientName)
print("Modality:    ", ds.Modality)
print("Study Date:  ", ds.StudyDate)
print("Manufacturer:", ds.Manufacturer)
print("Image size:  ", ds.Rows, "x", ds.Columns, "pixels")