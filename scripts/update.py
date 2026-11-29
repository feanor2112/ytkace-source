#!/usr/bin/env python3
"""Rebuild source.json from the latest itzzace/ytkace GitHub releases.

SideStore checks that the IPA's CFBundleShortVersionString matches the source's
"version". YTKACE IPAs report the *YouTube* version (e.g. 21.47.6), so that is
what we publish as "version"; the YTKACE version goes in the description.
"""
import json, os, re, urllib.request

UPSTREAM = "itzzace/ytkace"
KEEP = 5  # how many past versions to list
ASSET_RE = re.compile(r"^YTKACE_(?P<tweak>[\d.]+)_YouTube_(?P<yt>\d[\d.]*)\.ipa$")  # skips the iOS16 build
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "source.json")


def gh(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "ytkace-source-updater"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


versions = []
for rel in gh(f"https://api.github.com/repos/{UPSTREAM}/releases?per_page=20"):
    if rel.get("draft") or rel.get("prerelease"):
        continue
    for a in rel["assets"]:
        m = ASSET_RE.match(a["name"])
        if m:
            versions.append({
                "version": m["yt"],
                "buildVersion": m["yt"],
                "date": rel["published_at"],
                "localizedDescription": f"YTKACE {m['tweak']} on YouTube {m['yt']}.\n\n{(rel.get('body') or '').strip()}"[:4000],
                "downloadURL": a["browser_download_url"],
                "size": a["size"],
                "minOSVersion": "17.0",
            })
            break
    if len(versions) >= KEEP:
        break

if not versions:
    raise SystemExit("no matching YTKACE IPA found upstream; leaving source.json unchanged")

latest = versions[0]
source = {
    "name": "YTKACE (personal mirror source)",
    "identifier": "io.github.ytkace-source",
    "subtitle": "Points at the official itzzace/ytkace release IPAs",
    "description": "Self-updating SideStore source for YTKACE. Downloads come straight from github.com/itzzace/ytkace releases; this repo only hosts the JSON.",
    "website": f"https://github.com/{UPSTREAM}",
    "apps": [{
        "name": "YTKACE",
        "bundleIdentifier": "com.google.ios.youtube",
        "developerName": "itzzace",
        "subtitle": "Open-source YouTube enhancer",
        "localizedDescription": "Ad blocking, background playback, PiP, SponsorBlock, downloads, queue, Liquid Glass and more. Maintained by itzzace.",
        "iconURL": f"https://raw.githubusercontent.com/{UPSTREAM}/main/SafariExtension/Resources/images/icon-512.png",
        "tintColor": "FF0033",
        "category": "entertainment",
        "versions": versions,
        # legacy single-version fields for older parsers
        "version": latest["version"],
        "versionDate": latest["date"],
        "versionDescription": latest["localizedDescription"],
        "downloadURL": latest["downloadURL"],
        "size": latest["size"],
        "appPermissions": {"entitlements": [], "privacy": {}},
    }],
    "news": [],
}

new = json.dumps(source, indent=2, ensure_ascii=False) + "\n"
old = open(OUT).read() if os.path.exists(OUT) else ""
if new != old:
    open(OUT, "w").write(new)
    print(f"updated: latest = YouTube {latest['version']}")
else:
    print("no change")
