# separating scanned from image-based pdf
from pathlib import Path
from ocrmypdf import OcrOptions
import ocrmypdf
from tempfile import TemporaryDirectory
import pymupdf
import re
from torchgen.gen_functionalization_type import return_from_mutable_noop_redispatch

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
        options = OcrOptions( #run conditions for ocr
            pages=scan_pages,
            input_file=str(pdf_path),
            output_file=str(Path(Path.cwd(), "test_docs", "test_ocr_output.pdf")),
            deskew=True,
            rotate_pages=True,
            skip_text=True,
            output_type="pdf",
            optimize=0,
            languages=['eng']
        )
        ocrmypdf.ocr(options) #running ocr
        extraction_path = temp_output #assign file to downstream extraction
        if not extraction_path.exists():
            print(f"{extraction_path} does not exist")

        print("output size: ", extraction_path.stat().st_size, "bytes")
else:
        print("no scanned pages in document")
        extraction_path = pdf_path #assign source file for extraction if no scans are present

match = re.search(r"Field ID:\s*([A-Z0-9]{8})\b", text)

if match:
    field_id = match.group(1)
    print(field_id)

with pymupdf.open(str(Path(Path.cwd(), "test_docs", "test_ocr_output.pdf"))) as doc:
    print("Total pages:", len(doc))
    for index, page in enumerate(doc):
        page_text = page.get_text("text")
        if "CHAIN OF CUSTODY FORM" in page_text:
            print(f"\nPage {index + 1} is a coversheet")
        elif "STRATEGIC MONITORING PLAN Field Sheet" in page_text:
            print(f"\nPage {index + 1} is a field sheet")
            print()
        elif "CALIBRATION AND VERIFICATION" in page_text:
            print(f"\nPage {index + 1} is a calibration log")
        elif "Chain of Custody Record" in page_text:
            print(f"\nPage {index + 1} is a Chain of Custody Record")
        else:
            print(f"\nPage {index + 1} is an unrecognized document type")
        #
        # print(f"\nPage {index + 1}")
        # print("Characters extracted: ", len(page_text))
        # print("Text preview: ", repr(page_text[:300]))
