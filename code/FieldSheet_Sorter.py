# separating scanned from image-based pdf
from pathlib import Path
from tempfile import TemporaryDirectory
from pyprojroot import here
import shutil
import sorter_utils
import pymupdf
import re
import os
import sys

tesseract_dir = r"C:\Users\Schirmer_N\AppData\Local\Tesseract-OCR" #path to folder containing tesseract.exe
os.environ["PATH"] += os.pathsep + tesseract_dir + os.pathsep + os.environ.get("PATH", "") #appending path to PATH variable
#os.environ.get("PATH") #uncomment and paste output into text to check that path was appended correctly

from ocrmypdf import OcrOptions
import ocrmypdf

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