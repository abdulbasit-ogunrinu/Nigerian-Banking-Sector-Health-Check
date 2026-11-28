import sys
from pypdf import PdfReader
p = sys.argv[1]
r = PdfReader(p)
out = []
for i, page in enumerate(r.pages):
    try:
        t = page.extract_text() or ""
    except Exception as e:
        t = ""
    out.append(f"\n===== PAGE {i+1} =====\n" + t)
open(sys.argv[2], "w", encoding="utf-8").write("".join(out))
print(len(r.pages), "pages")
