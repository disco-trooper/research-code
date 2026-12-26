"""Text ze stažených dokumentů (pdftotext, u skenů tesseract ces, prvních 6 stran)."""
import subprocess, sys, tempfile, zipfile, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from spolecne import KOREN
D = KOREN/"data/weby/dok"
def text(p):
    t = p.with_suffix(p.suffix + ".txt")
    if t.exists(): return
    s = ""
    if p.suffix == ".pdf":
        s = subprocess.run(["pdftotext","-layout",p,"-"],capture_output=True,text=True,errors="replace").stdout
        if len(re.findall(r"\w", s)) < 150:
            with tempfile.TemporaryDirectory() as d:
                subprocess.run(["pdftoppm","-r","200","-l","6","-gray","-png",p,d+"/s"],capture_output=True)
                s = "[OCR]\n" + "\n".join(subprocess.run(["tesseract",str(i),"-","-l","ces","--psm","4"],capture_output=True,text=True,env={"OMP_THREAD_LIMIT":"1","PATH":"/opt/homebrew/bin:/usr/bin"}).stdout for i in sorted(Path(d).glob("*.png")))
    elif p.suffix == ".docx":
        try: s = re.sub(r"<[^>]+>"," ",re.sub(r"</w:p>","\n",zipfile.ZipFile(p).read("word/document.xml").decode()))
        except Exception as e: s = f"[{e}]"
    elif p.suffix == ".doc":
        s = subprocess.run(["textutil","-convert","txt","-stdout",p],capture_output=True,text=True,errors="replace").stdout
    t.write_text(s)
with ThreadPoolExecutor(3) as e: list(e.map(text, [p for p in D.iterdir() if p.suffix in (".pdf",".docx",".doc")]))
