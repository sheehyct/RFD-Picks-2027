#!/usr/bin/env python3
"""Build family.html: personal.html with Chris's picks preloaded.

Opens straight to C shift, group 6C, and the awarded days in
tools/family-preset.json, with no setup prompt. Run after build-personal.py:

    python3 tools/build-family.py

To update the picks: export from the planner, save over tools/family-preset.json,
rebuild and push. Edits a viewer makes are saved on their device, but a new
preset replaces them (the storage key includes a hash of the preset).
"""
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE_LINE = '  <script type="__bundler/template">'

preset = json.loads((ROOT / "tools" / "family-preset.json").read_text(encoding="utf-8"))
preset_js = json.dumps(preset, separators=(",", ":"))
tag = hashlib.sha1(preset_js.encode()).hexdigest()[:8]

PATCHES = [
    ("title",
     "<title>RFD 2027 Pick Planner (Personal)</title>",
     "<title>RFD 2027 Pick Planner (Family)</title>"),
    ("home-screen name",
     'name="apple-mobile-web-app-title" content="My Picks 2027"',
     'name="apple-mobile-web-app-title" content="Chris Picks 2027"'),
    ("manifest link",
     "link('manifest', 'personal.webmanifest')",
     "link('manifest', 'family.webmanifest')"),
    ("preset + own storage key",
     "  KEY = 'rfd-pick-planner-2027-v1';\n",
     f"  PRESET = {preset_js};\n  KEY = 'rfd-pick-planner-2027-family-{tag}';\n"),
    ("load preset when nothing saved",
     "    if (!d || !d.sets) {\n",
     "    if (!d || !d.sets) d = JSON.parse(JSON.stringify(this.PRESET));\n    if (!d || !d.sets) {\n"),
    ("footer",
     "Personal version with calendar holidays.",
     "Family version with Chris's picks preloaded."),
]


def main():
    lines = (ROOT / "personal.html").read_text(encoding="utf-8").split("\n")
    at = lines.index(TEMPLATE_LINE) + 1
    template = json.loads(lines[at])
    for name, old, new in PATCHES:
        if template.count(old) != 1:
            raise SystemExit(f"patch '{name}' matched {template.count(old)} times, expected 1")
        template = template.replace(old, new)
    lines[at] = json.dumps(template).replace("</", "<\\u002F")
    html = "\n".join(lines)
    outer = "<title>RFD 2027 Pick Planner (Personal)</title>"
    if html.count(outer) != 1:
        raise SystemExit("outer <title> not found")
    html = html.replace(outer, "<title>RFD 2027 Pick Planner (Family)</title>")
    (ROOT / "family.html").write_text(html, encoding="utf-8")

    manifest = json.loads((ROOT / "personal.webmanifest").read_text(encoding="utf-8"))
    manifest.update(id="family.html", start_url="family.html",
                    name="RFD 2027 Pick Planner (Family)", short_name="Chris Picks 2027")
    (ROOT / "family.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("wrote family.html and family.webmanifest")


if __name__ == "__main__":
    main()
