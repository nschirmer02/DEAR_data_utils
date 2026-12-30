#file containing all function definitions used in main
import zipfile

#rewriting sheet sorting to generate dict rather than just lists
def generate_file_lookup (doc_path):
    import pymupdf
    import re
    with pymupdf.open(str(doc_path)) as doc:
        rq_match = re.search(r'RQ(?:\D*\d){10}', str(doc_path)).group() #getting rq from inital pdf name
        sample_date = re.search(r'\d{8}', str(doc_path)).group() #getting date from file name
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
    return lookup_dict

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

#function for constructing calsheet file name from lookup dict
def get_cal_fname(dict):
    meter_list = [item['site_meter'] for item in lookup_dict if 'site_meter' in item]#list of all meter names in lookup dict
    if len(set(meter_list)) == 1: #making sure there are no more than one meter types
        meter_id = set(meter_list).pop()
        fname = f"Calibration_{meter_id}_{sample_date}.pdf" #constructing filename to append to dict
    elif len(set(meter_list)) > 1:
        print("INPUT ERROR: MORE THAN ONE METER") #if
        fname = f"Calibration_{sample_date}.pdf"
    else:
        print("INPUT ERROR: NO METERS DETECTED")
        fname = f"Calibration_{sample_date}.pdf"
    return fname

#function for pulling site ids from page_text strings
def get_site_id(pgtxt):
    import re
    if re.search(r"Field ID:\s*\\n([A-Z0-9]{8})\b", pgtxt):
        site_id = re.search(pattern = r"(?:Field ID:)(?:\s*([A-Z0-9]{8})\b)", string = pgtxt).group(1)
        print(f'Site ID: {site_id}')
    else:
        print("no site id found")
        site_id = None
    return site_id

#function for pulling meter ids from page_text strings
def get_meter(pgtxt):
    import re
    if re.search(r'Meter ID:\s*\n([a-zA-Z]+)', pgtxt):
        meter_id = re.search(r'Meter ID:\s*\n([a-zA-Z]+)', pgtxt).group(1)
    else:
        print('no meter id found')
        meter_id = None
    return meter_id


