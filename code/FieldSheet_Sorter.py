# separating scanned from image-based pdf
from pathlib import Path
from tempfile import TemporaryDirectory
from pyprojroot import here
from contextlib import ExitStack
import shutil
import sorter_utils as su
import pymupdf
import re
import os
import sys

tesseract_dir = r"C:\Users\Schirmer_N\AppData\Local\Tesseract-OCR" #path to folder containing tesseract.exe
os.environ["PATH"] += os.pathsep + tesseract_dir + os.pathsep + os.environ.get("PATH", "") #appending path to PATH variable
#os.environ.get("PATH") #uncomment and paste output into text to check that path was appended correctly

from ocrmypdf import OcrOptions
import ocrmypdf

pdf_path = str(Path(Path.cwd(), 'test_docs', "RQ-2026-06-08-17_06112026.pdf")) #path to document
scan_pages = ','.join(map(str, su.get_scanned_pages(pdf_path)))

with ExitStack() as stack:
    if scan_pages:
        tmpdir = stack.enter_context(TemporaryDirectory())
        temp_output = Path(tmpdir, f"{Path(pdf_path).name}") #tmpfile storage location
        extraction_path = Path(here(f'output/{Path(pdf_path).name}')) #output location for completed pdf
        options = OcrOptions( #run conditions for ocr
            pages=scan_pages,
            input_file=pdf_path,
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
        print("no scanned pages in document")
        temp_output = pdf_path  # assign source file for extraction if no scans are present
    new_doc=stack.enter_context(pymupdf.open(temp_output))
    import pymupdf
    import re
    import sorter_utils as su
    rq_match = re.search(r'RQ(?:\D*\d){10}', str(temp_output)).group() #getting rq from inital pdf name
    sample_date = re.search(r'\d{8}', str(temp_output)).group() #getting date from file name
    lookup_dict = []
    print("Total pages:", len(new_doc))
    for index, page in enumerate(new_doc):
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
                'mon_id': su.get_site_id(page_text),
                'site_meter': su.get_meter(page_text),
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
            test_text = page_text
    for item in lookup_dict:
        if item["doc_type"] == "CAL":
            item["fname"] = su.get_cal_fname(lookup_dict)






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


#output from su.generate_file_lookup(extraction_path) works through this example
#lkup = su.generate_file_lookup(extraction_path)
#fname = [item['fname'] for item in lkup if 'fname' in item]
#page_lookup = dict(enumerate(fname))
#result = {}
#for idx, fname in page_lookup.items():
#   result.setdefault(fname, []).append(idx)
