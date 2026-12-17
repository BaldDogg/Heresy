"""Build the static site in public/, independent of the GitHub project URL."""
import hashlib
import os,subprocess,sys,shutil,tarfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
source=ROOT/"game"
public = ROOT / "public"
# Keep the deployed game unlisted and its URL stable across builds.
# This is a public static site. The route is not an access control.
pages = os.environ.get("GITHUB_ACTIONS") == "true"
route = hashlib.sha256(b"78c4bc74e6035a77dd0267cec114cf22").hexdigest()[:32]
out = public / route if pages else public
if list(source.rglob("*.webp")):raise SystemExit("Unexpected photo asset")
subprocess.run([sys.executable,"-m","pygbag","--build","--no_opt","--icon","favicon.png","--template","arcade.tmpl","game"],check=True)
out.mkdir(parents=True, exist_ok=True)
for path in ("game.tar.gz","index.html","favicon.png"):
    shutil.copyfile(source/"build"/"web"/path,out/path)
shutil.copyfile(ROOT/"cover.png",out/"cover.png")
(public/".nojekyll").touch()
with tarfile.open(out/"game.tar.gz") as tar:
    paths=set(tar.getnames())
    assert "assets/main.py" in paths and not any("office.webp" in n for n in paths)

index=out/"index.html"
html=index.read_text(encoding="utf-8")
assert "/* ROOM_CLIENT */" in html
index.write_text(html.replace("/* ROOM_CLIENT */", (ROOT/"room.js").read_text(encoding="utf-8")),encoding="utf-8")

if pages:
    # Old bookmarks, including those with ?v=..., must not load or link to the game.
    root_page = public / "index.html"
    root_page.write_text(
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        '<meta name="robots" content="noindex,nofollow,noarchive">'
        '<title>Страница недоступна</title><p>Страница недоступна.</p></html>',
        encoding="utf-8",
    )
    assert {p.name for p in public.iterdir()} == {route, "index.html", ".nojekyll"}
    assert route not in root_page.read_text(encoding="utf-8")
    assert 'name="robots" content="noindex' in html
    assert 'name="referrer" content="no-referrer"' in html
    for name in ("index.html", "game.tar.gz", "cover.png", "favicon.png"):
        assert (out / name).stat().st_size > 0
    print("Verified isolated Pages build and unlinked landing page.")
