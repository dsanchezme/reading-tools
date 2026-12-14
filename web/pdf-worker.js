// Converts a PDF into an EPUB on the device, with pdf2epub running in Pyodide.
// It runs in its own worker so the page stays responsive during a long conversion, and the
// PDF library (PyMuPDF, about 17 MB) is downloaded only the first time a PDF is added.
importScripts("pyodide/pyodide.js");

let ready = null;

async function start() {
  const pyodide = await loadPyodide({ indexURL: "pyodide/" });
  postMessage({ type: "status", message: "Preparing the PDF converter…" });
  await pyodide.loadPackage("pymupdf");
  const files = await (await fetch("py/pdf-manifest.json")).json();
  for (const f of files) {
    const src = await (await fetch("py/" + f)).text();
    const dir = f.split("/").slice(0, -1).join("/");
    if (dir) pyodide.FS.mkdirTree("/home/pyodide/" + dir);
    pyodide.FS.writeFile("/home/pyodide/" + f, src);
  }
  pyodide.runPython("import sys; sys.path.insert(0, '/home/pyodide')");
  return { pyodide, bridge: pyodide.pyimport("pdf_bridge") };
}

onmessage = async (e) => {
  const { name, data } = e.data;
  try {
    ready = ready || start();
    const py = await ready;
    postMessage({ type: "status", message: "Converting the PDF…" });
    // the file's name becomes the title when the PDF doesn't carry one
    const safe = (name || "document.pdf").replace(/[\/\\\0]/g, "_");
    const path = "/tmp/" + (safe.toLowerCase().endsWith(".pdf") ? safe : safe + ".pdf");
    py.pyodide.FS.writeFile(path, data);
    const result = JSON.parse(py.bridge.convert_pdf(path));
    py.pyodide.FS.unlink(path);
    if (result.error) {
      postMessage({ type: "error", message: result.error });
      return;
    }
    const epub = py.pyodide.FS.readFile(result.epub);
    py.pyodide.FS.unlink(result.epub);
    postMessage({ type: "done", epub, notes: result.notes, headings: result.headings }, [epub.buffer]);
  } catch (err) {
    ready = null;
    postMessage({ type: "error", message: String((err && err.message) || err) });
  }
};
