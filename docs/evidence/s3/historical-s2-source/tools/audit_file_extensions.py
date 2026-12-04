"""Read-only, bounded D13 ecosystem snapshot. Absence is never a uniqueness proof."""
from pathlib import Path
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime
import hashlib
import json
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output",type=Path,default=ROOT/"target"/("ecosystem-"+datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")+".json"))
parser.add_argument("--client-date",help="Explicit client-local date; UTC capture time is always recorded")
options=parser.parse_args()
destination=options.output
if destination.exists():
    raise SystemExit("Refusing to overwrite an existing audit snapshot; choose a new --output path")
destination.parent.mkdir(parents=True,exist_ok=True)
EXTENSIONS = [".cclng", ".ccir", ".ccl", ".cclx", ".cclsrc"]
HEADERS = {"User-Agent": "CCL-D13-P0-read-only-audit", "Accept": "application/json"}
SOURCES = {
    "linguist": "https://raw.githubusercontent.com/github-linguist/linguist/main/lib/linguist/languages.yml",
    "shared_mime_info": "https://gitlab.freedesktop.org/xdg/shared-mime-info/-/raw/master/data/freedesktop.org.xml.in",
    "iana_media_types": "https://www.iana.org/assignments/media-types/media-types.xml",
    "github_code_search": "https://api.github.com/search/code?q=extension%3Acclng+-repo%3Ashang0616%2FCCL&per_page=5",
    "gitlab_code_search": "https://gitlab.com/api/v4/search?scope=blobs&search=cclng",
}


def fetch(item):
    name, url = item
    try:
        request = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(request, timeout=25) as response:
            data = response.read()
            return name, dict(url=url, final_url=response.url, status=response.status,
                              bytes=len(data), sha256=hashlib.sha256(data).hexdigest()), data
    except (urllib.error.URLError, TimeoutError) as e:
        return name, dict(url=url, status=getattr(e, "code", None), error=str(e), coverage="not completed"), None


results = {}
with ThreadPoolExecutor(max_workers=5) as pool:
    for name, record, data in pool.map(fetch, SOURCES.items()):
        if data is not None:
            text = data.decode("utf-8", errors="replace")
            if name == "linguist":
                lines = text.splitlines()
                languages, current = [], None
                for line in lines:
                    if line and not line[0].isspace() and line.endswith(":"):
                        current = line[:-1]
                    if any(re.search(r"(?<![\w])"+re.escape(ext)+r"(?![\w])", line) for ext in EXTENSIONS):
                        languages.append(dict(language=current, line=line.strip()))
                record.update(matches=languages, scope="literal extension entries in this single languages.yml snapshot")
            elif name == "shared_mime_info":
                try:
                    tree = ET.fromstring(data)
                    hits = []
                    for media in tree.iter():
                        if media.tag.endswith("mime-type"):
                            globs = [e.get("pattern") for e in media.iter() if e.tag.endswith("glob")]
                            exact = [g for g in globs if g and g.lower() in ["*"+e for e in EXTENSIONS]]
                            if exact:
                                hits.append(dict(mime_type=media.get("type"), patterns=exact))
                    record.update(matches=hits, scope="literal glob entries; not all Linux installations")
                except ET.ParseError as e:
                    record.update(parse_error=str(e), coverage="not completed")
            elif name == "iana_media_types":
                tree = ET.fromstring(data)
                names = [e.text for e in tree.iter() if e.tag.endswith("name") and e.text]
                record.update(matches=[n for n in names if any(t in n.casefold() for t in ("cclng", "ccir"))],
                              scope="registered MIME names only; IANA is not a file-extension uniqueness registry")
            elif name.endswith("code_search"):
                payload = json.loads(text)
                record.update(total_count=payload.get("total_count"), scope="single public API request, not exhaustive")
        results[name] = record

marketplace = []
for word in ["cclng", "ccir", "ccl", "cclx", "cclsrc"]:
    url = "https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery"
    payload = {"filters": [{"criteria": [{"filterType": 8, "value": "Microsoft.VisualStudio.Code"},
                                            {"filterType": 10, "value": word}],
                              "pageNumber": 1, "pageSize": 100}], "flags": 0}
    try:
        request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={
            **HEADERS, "Content-Type": "application/json", "Accept": "application/json;api-version=3.0-preview.1"})
        with urllib.request.urlopen(request, timeout=25) as response:
            data = response.read()
        body = json.loads(data)
        found = [dict(publisher=e.get("publisher", {}).get("publisherName"), extension=e.get("extensionName"))
                 for group in body.get("results", []) for e in group.get("extensions", [])]
        marketplace.append(dict(query=word, url=url, status=200, matches=found,
                                response_sha256=hashlib.sha256(data).hexdigest(),
                                scope="first 100 catalog search matches; not extension manifest glob enumeration"))
    except (urllib.error.URLError, TimeoutError) as e:
        marketplace.append(dict(query=word, url=url, status=getattr(e, "code", None), error=str(e), coverage="not completed"))

local = []
if os.name == "nt":
    import winreg
    for extension in EXTENSIONS:
        entry = dict(extension=extension, scope="read-only HKEY_CLASSES_ROOT on this Windows installation")
        try:
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, extension, 0, winreg.KEY_READ) as key:
                entry["present"] = True
                for value in ["", "Content Type"]:
                    try:
                        entry["ProgID" if value == "" else "content_type"] = winreg.QueryValueEx(key, value)[0]
                    except FileNotFoundError:
                        pass
        except FileNotFoundError:
            entry["present"] = False
        except OSError as e:
            entry["error"] = str(e)
        local.append(entry)

def inspect_manifest(item):
    publisher, name = item
    url = f"https://{publisher}.gallery.vsassets.io/_apis/public/gallery/publisher/{publisher}/extension/{name}/latest/assetbyname/Microsoft.VisualStudio.Code.Manifest"
    entry = dict(extension=publisher+"."+name, url=url, scope="selected public extension manifests only, never installed")
    try:
        request = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
        with urllib.request.urlopen(request, timeout=25) as response:
            data = response.read()
        body = json.loads(data)
        entry.update(status=200, manifest_sha256=hashlib.sha256(data).hexdigest(), version=body.get("version"), languages=body.get("contributes", {}).get("languages", []))
    except (urllib.error.URLError, TimeoutError) as e:
        entry.update(status=getattr(e, "code", None), error=str(e))
    return entry


selected = [("jaredready", "ccl-language-support"), ("DSHICS", "ccl-tools"), ("u2berggeist", "cfxlanguage"),
            ("jason-whittle", "cerner-ccl-language-support"), ("ccirello", "go-no-syntax-highlight"), ("ccirello", "override-go")]
with ThreadPoolExecutor(max_workers=6) as pool:
    manifests = list(pool.map(inspect_manifest, selected))

report = dict(client_date=options.client_date, captured_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              decision_status="Recommended baseline; not Accepted", globally_unique=None,
              registry_snapshots=results, marketplace=marketplace, selected_marketplace_manifests=manifests, local_windows_associations=local,
              limits=["No global code-search, trademark or legal clearance claim", "No macOS installation tested",
                      "Marketplace search is not a complete manifest association scan", "No registry or editor settings modified",
                      "Public search can miss unindexed/private uses; project self-hits must be excluded"])
destination.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps(dict(decision_status=report["decision_status"],globally_unique=None,
    registries={k:dict(status=v.get("status"),matches=len(v.get("matches",[])),coverage=v.get("coverage",v.get("scope"))) for k,v in results.items()},
    marketplace=[dict(query=m["query"],status=m["status"],matches=len(m.get("matches",[]))) for m in marketplace],
    selected_manifests=len(manifests),local_associations=sum(e.get("present",False) for e in local)),ensure_ascii=False,indent=2))
