# separating scanned from image-based pdf
from pathlib import Path
from tempfile import TemporaryDirectory
from pyprojroot import here
import shutil
import pymupdf
import re
import os
import sys

tesseract_dir = r"C:\Users\Schirmer_N\AppData\Local\Tesseract-OCR" #path to folder containing tesseract.exe
os.environ["PATH"] += os.pathsep + tesseract_dir + os.pathsep + os.environ.get("PATH", "") #appending path to PATH variable
#os.environ.get("PATH") #uncomment and paste output into text to check that path was appended correctly

from ocrmypdf import OcrOptions
import ocrmypdf

def get_scanned_pages(pdf_path: Path):
    import pymupdf  # PyMuPDF
    doc = pymupdf.open(pdf_path)  # opening the document
    scans = []  # creating null list to append page num into
    for page in doc:
        text = page.get_text("words")  # getting text to generate in a list format
        if len(text) == 0:  # appending page numbers to the scanned_pages list if the text object is a null list
            print(f"{page.number + 1} is a scanned document")
            scans.append(page.number + 1)
        else:
            print(f"{page.number + 1} is a text document")
    return scans

pdf_path = Path(Path.cwd(), 'test_docs', "RQ-2026-09-21-26_09232026.pdf") #path to document
scan_pages = ','.join(map(str, get_scanned_pages(pdf_path)))

if scan_pages:
    with TemporaryDirectory() as tmpdir:
        temp_output = Path(tmpdir, "ocr_output.pdf") #tmpfile storage location
        extraction_path = Path(here('test_docs/test_output.pdf')) #output location for completed pdf
        options = OcrOptions( #run conditions for ocr
            pages=scan_pages,
            input_file=str(pdf_path),
            output_file=temp_output,
            deskew=True,
            rotate_pages=True,
            skip_text=True,
            output_type="pdf",
            optimize=0,
            languages=['eng']
        )
        ocrmypdf.ocr(options) #running ocr
        if not temp_output.exists():
            print(f"{temp_output} does not exist, OCR failed")
        else:
            print("output size: ", temp_output.stat().st_size, "bytes")
            shutil.move(temp_output, extraction_path)
else:
        print("no scanned pages in document")
        extraction_path = pdf_path #assign source file for extraction if no scans are present

match = re.search(r"Field ID:\s*([A-Z0-9]{8})\b", text)

if match:
    field_id = match.group(1)
    print(field_id)

#creating empty lists to construct lookup db


#Coversheet = CVSHT
#Fieldsheet = FLDSHT
#Calsheet = CAL

with pymupdf.open(str(extraction_path)) as doc:
    rq_match = re.search(r'RQ(?:\D*\d){10}', str(pdf_path)).group() #getting rq from inital pdf name
    sample_date = re.search(r'\d{8}', str(pdf_path)).group() #getting date from file name
    mon_id = []  # win no. of the site associated with the fieldsheet
    doc_type = []  # assigning document type:
    site_meter = [] #getting the list of meter names
    print("Total pages:", len(doc))
    for index, page in enumerate(doc):
        page_text = page.get_text("text")
        if "CHAIN OF CUSTODY FORM" in page_text:
            print(f"\nPage {index + 1} is a coversheet")
            doc_type.append("COVSHT")
            mon_id.append("NA")
            site_meter.append("NA")
        elif "STRATEGIC MONITORING PLAN Field Sheet" in page_text:
            print(f"\nPage {index + 1} is a field sheet")
            doc_type.append("FLDSHT")
            match = re.search(r"Field ID:\s*([A-Z0-9]{8})\b", page_text)
            if re.search(r"Field ID:\s*([A-Z0-9]{8})\b", page_text):
                site_id = re.search(r"(?:Field ID:)(?:\s*([A-Z0-9]{8})\b)", page_text).group(1)
                mon_id.append(site_id)
                meter_id = re.search(r'Meter ID:\s*\n([a-zA-Z]+)', page_text).group(1)
                site_meter.append(meter_id)
            else:
                print("no site id found")
        elif "CALIBRATION AND VERIFICATION" in page_text:
            print(f"\nPage {index + 1} is a calibration log")
            doc_type.append("CAL")
            mon_id.append("NA")
            site_meter.append("NA")
        elif "Chain of Custody Record" in page_text:
            print(f"\nPage {index + 1} is a Chain of Custody Record")
            doc_type.append("LBCOC")
            mon_id.append("NA")
            site_meter.append("NA")
        else:
            print(f"\nPage {index + 1} is an unrecognized document type")
            doc_type.append("NA")
            mon_id.append("NA")
            site_meter.append("NA")

        #
        # print(f"\nPage {index + 1}")
        # print("Characters extracted: ", len(page_text))
        # print("Text preview: ", repr(page_text[:300]))

#testing regex patterns
with pymupdf.open(str(extraction_path)) as doc:
    print("Total pages:", len(doc))
    for index, page in enumerate(doc):
        page_text = page.get_text("text")
        print(index + 1)
        if re.search(r'RQ(?:\D*\d){10}', page_text):
            print(re.search(r'RQ(?:\D*\d){10}', page_text).group())
        else:
            print("NO RQ FOUND")
        if re.search(r"Field ID:\s*([A-Z0-9]{8})\b", page_text):
            print(re.search(r"(?:Field ID:)(?:\s*([A-Z0-9]{8})\b)", page_text).group(1))
        else:
            print("NOPE")



#IDEAS

#get_cal_fname()
#vars = site_meter (vector of meter names from each fieldsheet), meter_id (unique names in site_meter), meter_n (# of meter names), calsheet_n (# of calsheets)
#logic =IF calsheet_n and meter_n = 1:
#           site_meter = [re.search([[regex pattern to find meter name], page.get_text('text').group() for page in doc]
#           IF unique(site_meter) = 1:
#               meter_id = unique(site_meter)
#           ELSE:
#               print("INPUT ERROR: MORMON DETECTED")
#           fname.append("Calibration", meter_id, date)
#       ELSE:
#           print("INPUT ERROR: TOO MANY METERS, TRY AGAIN MORMON")
#           fname.append("Calibration", date)
#
#
#
def get_cal_fname(dict):
    meter_list = [item['site_meter'] for item in lookup_dict if 'site_meter' in item]#list of all meter names in lookup dict
    if len(set(meter_list)) == 1: #making sure there are no more than one meter types
        meter_id = set(site_meter).pop()
        fname = f"Calibration_{meter_id}_{sample_date}.pdf" #constructing filename to append to dict
    elif len(set(meter_list)) > 1:
        print("INPUT ERROR: MORE THAN ONE METER") #if
        fname = f"Calibration_{sample_date}.pdf"
    else:
        print("INPUT ERROR: NO METERS DETECTED")
        fname = f"Calibration_{sample_date}.pdf"
    return(fname)


def get_site_id(pgtxt):
    if re.search(r"Field ID:\s*([A-Z0-9]{8})\b", pgtxt):
        site_id = re.search(pattern = r"(?:Field ID:)(?:\s*([A-Z0-9]{8})\b)", string = pgtxt).group(1)
    else:
        print("no site id found")
        site_id = None
    return(site_id)

def get_meter(pgtxt):
    if re.search(r'Meter ID:\s*\n([a-zA-Z]+)', pgtxt):
        meter_id = re.search(r'Meter ID:\s*\n([a-zA-Z]+)', pgtxt).group(1)
    else:
        print('no meter id found')
        meter_id = None
    return(meter_id)

#rewriting sheet sorting to generate dict rather than just lists
with pymupdf.open(str(extraction_path)) as doc:
    rq_match = re.search(r'RQ(?:\D*\d){10}', str(pdf_path)).group() #getting rq from inital pdf name
    sample_date = re.search(r'\d{8}', str(pdf_path)).group() #getting date from file name
    lookup_dict = []
    print("Total pages:", len(doc))
    for index, page in enumerate(doc):
        page_text = page.get_text("text")
        if "CHAIN OF CUSTODY FORM" in page_text:
            print(f"\nPage {index + 1} is a coversheet")
            lookup_dict.append({
                'doc_type': "COVSHT"
            })
        elif "STRATEGIC MONITORING PLAN Field Sheet" in page_text:
            print(f"\nPage {index + 1} is a field sheet")
            lookup_dict.append({
                'doc_type': "FLDSHT",
                'mon_id': get_site_id(page_text),
                'site_meter': get_meter(page_text),
                'fname': f"{rq_match}_FieldSheet_{sample_date}.pdf"
            })
        elif "CALIBRATION AND VERIFICATION" in page_text:
            print(f"\nPage {index + 1} is a calibration log")
            lookup_dict.append({
                'doc_type': "CAL",
                'fname': None
            })
        elif "Chain of Custody Record" in page_text:
            print(f"\nPage {index + 1} is a Chain of Custody Record")
            lookup_dict.append({
                'doc_type': "LBCOC"
            })
        else:
            print(f"\nPage {index + 1} is an unrecognized document type")
    for item in lookup_dict:
        if item["doc_type"] == "CAL":
            item["fname"] = get_cal_fname(lookup_dict)




