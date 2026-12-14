"""PDF import for the web reader: pdf2epub, run in Pyodide inside a Web Worker.

The phone converts the PDF with the same analysis as the command line tool
(columns, headings, page headers and numbers, hyphenation, footnotes) and the
reader then opens the EPUB like any other book. Proofreading with LanguageTool
needs Java, so it stays on the computer.
"""

import json

from pdf2epub.convert import NoTextError, convert

# report issues worth telling the reader about (the rest are for people tuning a conversion)
SHOWN = {"scanned-pages", "no-headings"}


def convert_pdf(path: str, out: str = "/tmp/converted.epub") -> str:
    try:
        rep = convert(path, out, {}, None)
    except NoTextError as err:
        return json.dumps({"error": str(err)}, ensure_ascii=False)
    notes = [i["message"] for i in rep.get("issues", []) if i.get("code") == "scanned-pages"]
    return json.dumps({"epub": out, "notes": notes,
                       "headings": not any(i.get("code") == "no-headings" for i in rep.get("issues", []))},
                      ensure_ascii=False)
