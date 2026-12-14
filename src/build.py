"""Build AI-Engineer-Tracker.html from template.html and topics.json.

Run: python build.py
Keep topic ids stable when you edit topics.json: saved progress is keyed by id.
"""
import json
import pathlib

root = pathlib.Path(__file__).resolve().parent
data = json.loads((root / "topics.json").read_text(encoding="utf-8"))
tpl = (root / "template.html").read_text(encoding="utf-8")
assert tpl.count("__DATA__") == 1, "template must contain one __DATA__ placeholder"

ids = [x["id"] for s in data["sections"] for x in s["items"]]
assert len(ids) == len(set(ids)), "topic ids must be unique"

# points: a list of groups {"h": "sub-heading", "b": ["bullet", ...]}; plain strings still work.
# Bullets may use `code` and **bold**.
for s in data["sections"]:
    for x in s["items"]:
        for p in x.get("points", []):
            ok = isinstance(p, str) or (
                isinstance(p, dict) and isinstance(p.get("h"), str) and p["h"]
                and isinstance(p.get("b"), list) and p["b"] and all(isinstance(t, str) and t for t in p["b"])
            )
            assert ok, f"{x['id']}: each point must be a string or {{'h': str, 'b': [str, ...]}}"

payload = {"seed": data.get("seed", {}), "sections": data["sections"]}
if data.get("market"):
    payload["market"] = data["market"]
blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
out = root.parent / "AI-Engineer-Tracker.html"
out.write_text(tpl.replace("__DATA__", blob), encoding="utf-8")
print(f"wrote {out} ({len(data['sections'])} sections, {len(ids)} topics, {out.stat().st_size // 1024} KB)")
