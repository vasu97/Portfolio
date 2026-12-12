"""Print _tools/resume/resume.html to a PDF with headless Chrome.

Usage (from the portfolio folder):
    python -I _tools/resume/make_pdf.py [output.pdf]

Default output: assets/Vasu-Gondaliya-Resume.pdf
Text stays real text with embedded Inter fonts, so the file is small and ATS-readable.
"""
import os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = HERE / 'resume.html'
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'assets' / 'Vasu-Gondaliya-Resume.pdf'

CANDIDATES = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
]
browser = next((c for c in CANDIDATES if os.path.exists(c)), None)
if not browser:
    sys.exit('Chrome or Edge not found')

with tempfile.TemporaryDirectory() as profile:
    subprocess.run([
        browser, '--headless=new', '--disable-gpu', '--no-first-run',
        f'--user-data-dir={profile}',
        '--no-pdf-header-footer', '--generate-pdf-document-outline',
        '--virtual-time-budget=15000',
        f'--print-to-pdf={OUT}',
        SRC.as_uri(),
    ], check=True, capture_output=True, timeout=120)

print(f'wrote {OUT} ({OUT.stat().st_size:,} bytes)')
