"""Build the static site in public/, independent of the GitHub project URL."""
import os,subprocess,sys,shutil,tarfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
source=ROOT/"game"
out=ROOT/"public"
if list(source.rglob("*.webp")):raise SystemExit("Unexpected photo asset")
subprocess.run([sys.executable,"-m","pygbag","--build","--no_opt","--icon","favicon.png","--template","arcade.tmpl","game"],check=True)
out.mkdir(exist_ok=True)
for path in ("game.tar.gz","index.html","favicon.png"):
    shutil.copyfile(source/"build"/"web"/path,out/path)
shutil.copyfile(ROOT/"cover.png",out/"cover.png")
(out/".nojekyll").touch()
with tarfile.open(out/"game.tar.gz") as tar:
    paths=set(tar.getnames())
    assert "assets/main.py" in paths and not any("office.webp" in n for n in paths)

index=out/"index.html"
html=index.read_text(encoding="utf-8")
assert "/* ROOM_CLIENT */" in html
index.write_text(html.replace("/* ROOM_CLIENT */", (ROOT/"room.js").read_text(encoding="utf-8")),encoding="utf-8")
