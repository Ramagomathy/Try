from pathlib import Path
from pypdf import PdfReader

pdf_dir = Path("data/pdfs")
text_dir = Path("data/text")

text_dir.mkdir(parents= True, exist_ok=True)

for pdf_path in pdf_dir.glob("*.pdf"):
    text_path= text_dir / f"{pdf_path.stem}.txt"

    if text_path.exists():
        print("Already processed:",pdf_path.name)
        continue
    print("Processing:",pdf_path.name)

    reader = PdfReader(pdf_path)
    text_parts = []
    print("No. of pages:", len(reader.pages))

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        text_parts.append(
            f"\n---PAGE {page_number} ----\n{text}"
        )
    full_text= "\n".join(text_parts)

    text_path.write_text(full_text,encoding="utf-8")

    print("Pages:", len(reader.pages))
    print("Characters:", len(full_text))
    print("Saved:", text_path)

print("Done!!")
