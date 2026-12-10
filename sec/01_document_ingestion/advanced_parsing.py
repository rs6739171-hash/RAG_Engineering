from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))

PDF_DIR = ROOT / "data"/ "input" / "pdfs"

def classify_line(line:str)->str:
    words = line.split()
    if len(words) <= 10 and (line.isupper() or line.endswith(":")):
        return "heading"
    if len(re.findall(f"\s{2,}|\|",line))>=2:
        return "table-row"

    return "paragraph"

def parse_pdf(path:Path)->list[dict]:
    try:
        import pymupdf
    except ImportError as e:
        raise RuntimeError("Install pdf support with : pip install pymupdf") from e

    records = []

    with pymupdf.open(path) as pdf:
        for page_number,page in enumerate(pdf,1):
            blocks = page.get_text("block",sort = True)
            for block_number,block in enumerate(block,1):
                raw_text = block[4].strip()
                if raw_text:
                    raw_lines = [line for line in raw_text.splitlines() if line.strip()]
                    kind = (
                        "table-row"
                        if any(classify_line(line) == "table-row"for line in raw_lines)
                        else classify_line(raw_lines)
                    )
                    records.append(
                        {
                            "source": path.name,
                            "page": page_number,
                            "block":block,
                            "kind": kind,
                            "text": " ".join(raw_text.split())
                        }
                    )
    return records

def main()->None:
    pdfs = PDF_DIR.glob("*.pdf")
    if not pdfs:
        print("No pdf found add a pdf")
        return
    for pdf in pdfs:
        print(f"\n[Load]->{pdf.name}")
        try:
            records = parse_pdf(pdf)
        except RuntimeError as error:
            print(f"[dependency] {error}")
            return

        pages = {item["page"] for item in records}
        print(f"[parsed]{len(records)} block across {len(pages)} pages")