"""The web reader's Python bridge (run here with CPython; in the browser it runs in Pyodide)."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _bridge():
    spec = importlib.util.spec_from_file_location("bridge", ROOT / "web" / "bridge.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def sample_epub(tmp_path_factory):
    from make_sample import build as build_sample

    from pdf2epub.convert import convert

    d = tmp_path_factory.mktemp("web")
    build_sample(str(d / "s.pdf"))
    convert(str(d / "s.pdf"), str(d / "s.epub"), {}, None)
    return d / "s.epub"


def test_bridge_opens_book_and_plans_chapters(sample_epub):
    bridge = _bridge()
    info = json.loads(bridge.open_book(str(sample_epub)))
    assert info["language"] == "es" and info["dialogue"] in ("dash", "quotes")
    titles = [c["title"] for c in info["chapters"]]
    assert "CAPÍTULO I. La llegada" in titles
    ch = json.loads(bridge.chapter(titles.index("CAPÍTULO I. La llegada")))
    assert ch["utterances"][0][:2] == ["Capítulo uno.", "heading"]
    # every utterance points at a block the app can highlight
    assert all(0 <= u[4] < len(ch["blocks"]) for u in ch["utterances"])
    skip = json.loads(bridge.open_book(str(sample_epub), json.dumps({"notes": "skip"})))
    assert skip["chapters"] == info["chapters"]
    planned = json.loads(bridge.chapter(titles.index("CAPÍTULO I. La llegada")))
    assert not any(u[1] == "note" for u in planned["utterances"])


def test_web_modules_are_pure_python():
    """The browser only gets the modules listed in build.py: they must not import numpy, audio or engines."""
    sys.path.insert(0, str(ROOT / "web"))
    import build
    code = ("import sys; sys.modules['numpy'] = None; sys.modules['pymupdf'] = None\n"
            "import readaloud.prosody, readaloud.sources.epub, readaloud.lang\n")
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    for mod in build.PY_MODULES:
        assert (ROOT / mod).exists()


def test_bridge_plans_a_voice_sample():
    bridge = _bridge()
    utts = json.loads(bridge.plan_text("—¿Adónde vas tan temprano? —preguntó su madre, mientras encendía el fuego."))
    assert [u[1] for u in utts] == ["dialogue", "aside"]
    assert utts[0][0] == "¿Adónde vas tan temprano?"


def test_web_voices_match_the_desktop_default():
    """The phone's default Spanish voice is the desktop default, with the same expressive settings."""
    sys.path.insert(0, str(ROOT / "web"))
    import build

    from readaloud.voices import find

    es = next(v for v in build.WEB_VOICES if v["language"] == "es")
    desk = find("es-male")
    assert (es["model"], es["noise_scale"], es["noise_w"]) == (desk.model, desk.noise_scale, desk.noise_w)
    assert {v["language"] for v in build.WEB_VOICES} >= {"es", "en"}


def test_site_caches_the_app_but_not_the_voices(tmp_path):
    """The service worker stores the app on the first visit; Piper files are downloaded only on request."""
    sys.path.insert(0, str(ROOT / "web"))
    import build

    fake = tmp_path / "pyodide"
    fake.mkdir()
    for f in build.PYODIDE_FILES:
        (fake / f).write_text("x")
    out = tmp_path / "site"
    build.build(out, fake, piper=False, pdf=False)
    sw = (out / "sw.js").read_text(encoding="utf-8")
    assert '"piper-worker.js"' in sw and '"voices.json"' in sw and '"app.js"' in sw
    assert '"piper/' not in sw and '"voices/' not in sw
    assert "Cross-Origin-Embedder-Policy" in sw
    assert json.loads((out / "voices.json").read_text())["voices"] == []


def _pdf_bridge():
    spec = importlib.util.spec_from_file_location("pdf_bridge", ROOT / "web" / "pdf_bridge.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_pdf_import_converts_then_reads_like_any_book(tmp_path):
    """The phone converts a PDF with pdf2epub, then the reader opens the EPUB."""
    import make_documents

    make_documents.article(str(tmp_path / "paper.pdf"))
    result = json.loads(_pdf_bridge().convert_pdf(str(tmp_path / "paper.pdf"), str(tmp_path / "paper.epub")))
    assert result["epub"] and result["headings"] and result["notes"] == []
    info = json.loads(_bridge().open_book(result["epub"]))
    assert [c["title"] for c in info["chapters"]][1:] == ["2 Metodo", "3 Resultados"]


def test_pdf_import_explains_a_scan(tmp_path):
    import make_documents

    make_documents.scan(str(tmp_path / "scan.pdf"))
    result = json.loads(_pdf_bridge().convert_pdf(str(tmp_path / "scan.pdf"), str(tmp_path / "scan.epub")))
    assert "OCR" in result["error"]


def test_site_downloads_the_pdf_library_only_when_needed(tmp_path):
    """PyMuPDF's wheel is checked against Pyodide's lock file, shipped next to the runtime,
    and left out of the files cached on the first visit."""
    import hashlib
    sys.path.insert(0, str(ROOT / "web"))
    import build

    fake = tmp_path / "pyodide"
    fake.mkdir()
    for f in build.PYODIDE_FILES:
        (fake / f).write_text("x")
    wheel = b"not really a wheel"
    name = "pymupdf-1.26.3-cp313-none-pyemscripten_2025_0_wasm32.whl"
    (fake / "pyodide-lock.json").write_text(json.dumps({"packages": {"pymupdf": {
        "file_name": name, "sha256": hashlib.sha256(wheel).hexdigest()}}}))
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / name).write_bytes(wheel)
    out = tmp_path / "site"
    build.build(out, fake, cache, piper=False)
    assert (out / "pyodide" / name).read_bytes() == wheel
    sw = (out / "sw.js").read_text(encoding="utf-8")
    assert name not in sw and '"pdf-worker.js"' in sw and '"py/pdf_bridge.py"' in sw
    modules = json.loads((out / "py" / "pdf-manifest.json").read_text())
    assert all((out / "py" / m).exists() for m in modules)
    assert len(json.loads((out / "py" / "pdf-version.json").read_text())) == 12
    # every pdf2epub module the converter imports is shipped
    shipped = {m.removeprefix("pdf2epub/").removesuffix(".py") for m in modules if m.startswith("pdf2epub/")}
    imported = set()
    for m in modules:
        if m.startswith("pdf2epub/"):
            imported |= set(re.findall(r"^from \.(\w+) import", (ROOT / m).read_text(), re.M))
    assert imported <= shipped


def test_bridge_reports_numbering_and_follows_the_books_choice(tmp_path):
    import make_documents

    make_documents.numbered_list(str(tmp_path / "v.pdf"))
    epub = json.loads(_pdf_bridge().convert_pdf(str(tmp_path / "v.pdf"), str(tmp_path / "v.epub")))["epub"]
    bridge = _bridge()
    info = json.loads(bridge.open_book(epub, json.dumps({"numbers": "skip"})))
    assert info["numbered"]
    joined = json.loads(bridge.chapter(0))["blocks"]
    assert joined[1]["text"].startswith("Diez años") and "pueblos, así como brotó" in joined[1]["text"]
    json.loads(bridge.open_book(epub, json.dumps({"numbers": "read"})))
    printed = json.loads(bridge.chapter(0))["blocks"]
    assert printed[1]["text"].startswith("1. Diez") and printed[2]["text"].startswith("2. así")


def test_piper_worker_renews_the_phonemizer():
    """piper-phonemize's WebAssembly module breaks after about 80 runs; the worker must renew it well before."""
    src = (ROOT / "web" / "piper-worker.js").read_text(encoding="utf-8")
    runs = int(re.search(r"RUNS_PER_MODULE = (\d+)", src).group(1))
    assert 0 < runs < 80
