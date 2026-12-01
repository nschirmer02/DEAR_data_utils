# separating scanned from image-based pdf
from pathlib import Path
from ocrmypdf import OcrOptions
import ocrmypdf
from tempfile import TemporaryDirectory
import pymupdf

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

        temp_output = Path(tmpdir, "ocr_output.pdf")
        print(temp_output)
        options = OcrOptions(
            pages=scan_pages,
            input_file=pdf_path,
            output_file=str(temp_output),
            deskew=True,
            rotate_pages=True,
            skip_text=True,
            output_type="pdf",
            optimize=0,
            languages=['eng']
        )

        ocrmypdf.ocr(options)

        extraction_path = temp_output
else:
        extraction_path = pdf_path

ocr_doc=pymupdf.open(str(extraction_path))