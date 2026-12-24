"""Compare the tables of README.md and docs/ with the source files.

Reads the sources as text and as an AST. Imports no package code.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "ovos_ocp_youtube_plugin" / "__init__.py").read_text()
TREE = ast.parse(SOURCE)
CLASSES = {n.name: n for n in TREE.body if isinstance(n, ast.ClassDef)}
errors = []


def compare(label, documented, coded):
    print(f"{label}: {sorted(map(str, coded))}")
    if documented != coded:
        errors.append(f"{label}: page has {documented}, code has {coded}")


def page(name):
    return (ROOT / name).read_text()


def rows(name, heading):
    section = page(name).split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    lines = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in lines[2:]]


def ticked(cell):
    return set(re.findall(r"`([^`]+)`", cell))


def method(cls, name):
    return next(n for n in CLASSES[cls].body
                if isinstance(n, ast.FunctionDef) and n.name == name)


def enum_values(cls):
    return {n.value.value for n in CLASSES[cls].body if isinstance(n, ast.Assign)}


def keys_read(cls):
    found = set()
    for node in ast.walk(CLASSES[cls]):
        if (isinstance(node, ast.Call)
                and ast.unparse(node.func) == "self.settings.get"):
            found.add(node.args[0].value)
    if "super().extract_stream" in ast.unparse(CLASSES[cls]):
        found |= keys_read("OCPYoutubeExtractor")
    return found


def returned_keys(cls, name):
    found = set()
    func = method(cls, name)
    for node in ast.walk(func):
        if isinstance(node, ast.Assign):
            target = node.targets[0]
            text = ast.unparse(target)
            if text == "kmaps":
                found |= {v.value for v in node.value.values}
            elif text == "info" and isinstance(node.value, ast.Dict):
                found |= {k.value for k in node.value.keys}
            elif text.startswith("info[") and isinstance(target.slice, ast.Constant):
                found.add(target.slice.value)
        elif isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
            found |= {k.value for k in node.value.keys}
    return found


# prefixes
seis = next(n for n in ast.walk(method("OCPYoutubeExtractor", "supported_seis"))
            if isinstance(n, ast.Return)).value
compare("prefixes",
        {r[0].strip("`").removesuffix("//") for r in rows("docs/addresses.md", "Address forms")},
        {e.value for e in seis.elts})

# returned keys
table = {r[0]: ticked(r[1]) for r in rows("docs/addresses.md", "Returned keys")}
for label, cls, name in (("yt-dlp", "OCPYDLExtractor", "get_ydl_stream"),
                         ("pytube", "OCPPytubeExtractor", "get_pytube_stream"),
                         ("Invidious", "OCPInvidiousExtractor", "extract_stream")):
    compare(f"returned keys of {label}", table[label], returned_keys(cls, name))

# classes and the keys that they read
table = {r[0].strip("`"): ticked(r[2]) for r in rows("docs/python.md", "Classes")}
extractors = {n for n in CLASSES if n.startswith("OCP")}
compare("classes", set(table), extractors)
for cls in sorted(extractors & set(table)):
    compare(f"keys read by {cls}", table[cls], keys_read(cls))

# settings keys, values and defaults
keys = {r[0].strip("`"): r for r in rows("docs/python.md", "Keys")}
loop = next(n for n in ast.walk(method("OCPYoutubeExtractor", "__init__"))
            if isinstance(n, ast.For))
compare("settings keys", set(keys), {e.value for e in loop.iter.elts})
for key, enum in (("youtube_backend", "YoutubeBackend"),
                  ("youtube_live_backend", "YoutubeLiveBackend"),
                  ("ydl_backend", "YdlBackend")):
    compare(f"values of {key}", ticked(keys[key][1]), enum_values(enum))
assert "or YdlBackend.AUTO" in SOURCE
compare("default of ydl_backend", ticked(keys["ydl_backend"][2]), {"auto"})
hosts = method("OCPInvidiousExtractor", "get_invidious_hosts")
host = next(n.value.elts[0].value for n in ast.walk(hosts)
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.List)
            and isinstance(n.value.elts[0], ast.Constant))
assert "https://api.invidious.io/instances.json" in SOURCE
compare("default host", ticked(keys["invidious_host"][2]),
        {host, "api.invidious.io"})

# backend of each prefix that belongs to one backend class
backends = {r[0].strip("`").removesuffix("//"): r[2]
            for r in rows("docs/addresses.md", "Address forms")}
for label, cls in (("yt-dlp", "OCPYDLExtractor"), ("pytube", "OCPPytubeExtractor"),
                   ("Invidious", "OCPInvidiousExtractor")):
    for node in ast.walk(method(cls, "supported_seis")):
        if isinstance(node, ast.Return):
            for sei in node.value.elts:
                compare(f"backend of {sei.value}//", {backends[sei.value]}, {label})

# an unset key is stored as None, so the fallback branch decides the default
unset = "self.settings[k] = self.ocp_settings.get(k)" in SOURCE
compare("default of proxy_invidious", ticked(keys["proxy_invidious"][2]),
        {"false" if unset else "true"})
live = ast.unparse(method("OCPYoutubeChannelLiveExtractor", "extract_stream"))
redirect = live.rstrip().endswith("self.get_youtube_live_from_redirect(uri)")
compare("default of youtube_live_backend", ticked(keys["youtube_live_backend"][2]),
        {"redirect" if redirect else "pytube"})
select = ast.unparse(method("OCPYoutubeExtractor", "extract_stream"))
assert select.rstrip().endswith("return self.ydl.extract_stream(uri, video)")
compare("default of youtube_backend", {keys["youtube_backend"][2]},
        {"The yt-dlp backend"})
# these two prefixes end at the default backend
for sei in ("youtube", "youtube.channel.live"):
    compare(f"backend of {sei}//", {backends[sei]}, {"yt-dlp"})

# entry point
project = tomllib.loads(page("pyproject.toml"))["project"]
names = set(project["entry-points"]["opm.ocp.extractor"])
print(f"entry point: {sorted(names)}")
for name in names:
    if f"`{name}`" not in page("README.md") or "`opm.ocp.extractor`" not in page("README.md"):
        errors.append(f"README.md does not name the entry point {name}")

# what the plugin installs and does not install
text = " ".join(page("docs/sound-and-picture.md").split())
for name, installed in (("yt-dlp", True), ("yt-dlp-ejs", False)):
    verb = "installs" if installed else "does not install"
    print(f"sound-and-picture.md says that the plugin {verb} {name}")
    if f"{verb} `{name}`" not in text or (name in project["dependencies"]) != installed:
        errors.append(f"docs/sound-and-picture.md: wrong statement about {name}")

# names that the examples import from the package
for doc in ["README.md", *(f"docs/{p.name}" for p in (ROOT / "docs").glob("*.md"))]:
    for line in re.findall(r"^from ovos_ocp_youtube_plugin import (.+)$", page(doc), re.M):
        for name in line.split(","):
            print(f"{doc} imports {name.strip()}")
            if name.strip() not in CLASSES:
                errors.append(f"{doc}: {name.strip()} is not in the package")

# every page is in the index
pages = {p.name for p in (ROOT / "docs").glob("*.md")} - {"index.md"}
compare("index pages", set(re.findall(r"\]\(([a-z-]+\.md)\)", page("docs/index.md"))), pages)

for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
