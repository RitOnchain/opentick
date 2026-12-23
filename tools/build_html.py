#!/usr/bin/env python3
"""Builds the terminal page: inlines web/engine.js into web/terminal.src.html and writes
crates/server/src/assets/terminal.1.html to terminal.3.html (compiled into the binary) and docs/index.html
(the GitHub Pages demo). Run it after editing anything in web/."""
from pathlib import Path

root = Path(__file__).resolve().parent.parent
src = (root / "web" / "terminal.src.html").read_text()
engine = (root / "web" / "engine.js").read_text()
marker = "<script>/*ENGINE*/</script>"
assert src.count(marker) == 1, "terminal.src.html must contain the engine marker once"
page = src.replace(marker, "<script>\n" + engine + "</script>")

# The server embeds the page in PARTS pieces, cut between lines: Rattle can't prove a constant
# over 65,536 bytes yet. If a piece gets too big, raise PARTS here and in crates/server/src/main.rt.
PARTS = 3
size = len(page.encode())
pieces = [""] * PARTS
done = 0
for line in page.splitlines(keepends=True):
    pieces[min(done * PARTS // size, PARTS - 1)] += line
    done += len(line.encode())
assert "".join(pieces) == page and all(0 < len(piece.encode()) <= 65536 for piece in pieces)

assets = root / "crates" / "server" / "src" / "assets"
outputs = [(assets / f"terminal.{i}.html", piece) for i, piece in enumerate(pieces, 1)]
for out, text in [*outputs, (root / "docs" / "index.html", page)]:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"wrote {out.relative_to(root)} ({len(text.encode()) / 1024:.1f} KB)")
