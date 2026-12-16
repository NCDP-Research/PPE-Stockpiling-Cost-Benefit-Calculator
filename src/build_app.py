"""Rebuild index.html: regenerate src/model.js from spec.py and inline it into the page template."""
import subprocess, sys
from pathlib import Path

SRC = Path(__file__).parent
subprocess.run([sys.executable, str(SRC / "gen_web.py")], check=True, cwd=SRC)
page = (SRC / "app_template.html").read_text().replace("/*MODEL*/", (SRC / "model.js").read_text())
(SRC.parent / "index.html").write_text(page)
print("wrote index.html")
