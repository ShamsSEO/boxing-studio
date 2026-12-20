#!/usr/bin/env python3
"""
research.py — facts Wikipedia se (andaza kabhi nahi). Narration/Top-5 ke liye.

  python3 studio/tools/research.py page "Muhammad Ali"            # summary + key facts
  python3 studio/tools/research.py record "Anthony Joshua"        # boxing record (jahan mile)
  python3 studio/tools/research.py photos "Muhammad Ali" --project <p> --n 8

- Free-license Wikipedia photos -> studio/projects/<p>/photos/ + CREDITS.txt (description mein credit do).
- Sirf wahi fact likho jo yahan mile ya screen par dikhe.
"""
import argparse, json, os, re, sys, urllib.parse, urllib.request

UA = "BoxingStudio/1.0 (personal highlight tool)"
API = "https://en.wikipedia.org/w/api.php"
REST = "https://en.wikipedia.org/api/rest_v1"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def jget(url):
    return json.loads(get(url))


def summary(title):
    t = urllib.parse.quote(title.replace(" ", "_"))
    try:
        return jget(f"{REST}/page/summary/{t}")
    except Exception as e:
        return {"error": str(e)}


def cmd_page(title):
    s = summary(title)
    if s.get("error"):
        sys.exit("Wikipedia se nahi mila: " + s["error"])
    print("📄", s.get("title"))
    if s.get("description"):
        print("   ", s["description"])
    print()
    print(s.get("extract", "")[:1200])
    print("\n🔗", s.get("content_urls", {}).get("desktop", {}).get("page", ""))


def cmd_record(fighter):
    # pull the article wikitext and grep the infobox record line
    t = urllib.parse.quote(fighter)
    url = f"{API}?action=query&prop=revisions&rvprop=content&rvslots=main&format=json&titles={t}"
    try:
        data = jget(url)
    except Exception as e:
        sys.exit("fail: " + str(e))
    pages = data.get("query", {}).get("pages", {})
    txt = ""
    for p in pages.values():
        try:
            txt = p["revisions"][0]["slots"]["main"]["*"]
        except Exception:
            pass
    print("🥊", fighter, "— record (Wikipedia infobox):")
    found = False
    for key in ["total", "wins", "losses", "draws", "KO", "ko"]:
        for m in re.finditer(r"\|\s*%s\w*\s*=\s*([^\n|]+)" % key, txt, re.I):
            val = m.group(1).strip()
            if val and val[0].isdigit():
                print(f"   {key:8}: {val}")
                found = True
                break
    if not found:
        print("   infobox se record saaf nahi mila — page se khud parho:")
        cmd_page(fighter)


def cmd_photos(fighter, project, n):
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    pdir = os.path.join(root, "studio", "projects", project, "photos")
    os.makedirs(pdir, exist_ok=True)
    t = urllib.parse.quote(fighter)
    url = (f"{API}?action=query&prop=images&format=json&titles={t}&imlimit=60")
    data = jget(url)
    imgs = []
    for p in data.get("query", {}).get("pages", {}).values():
        for im in p.get("images", []):
            nm = im["title"]
            if re.search(r"\.(jpg|jpeg|png)$", nm, re.I) and "logo" not in nm.lower() and "icon" not in nm.lower():
                imgs.append(nm)
    creds = []
    got = 0
    for nm in imgs:
        if got >= n:
            break
        info = jget(f"{API}?action=query&prop=imageinfo&iiprop=url|extmetadata&format=json&titles=" + urllib.parse.quote(nm))
        for p in info.get("query", {}).get("pages", {}).values():
            ii = p.get("imageinfo", [])
            if not ii:
                continue
            src = ii[0]["url"]
            meta = ii[0].get("extmetadata", {})
            lic = meta.get("LicenseShortName", {}).get("value", "")
            if "fair use" in lic.lower() or "non-free" in lic.lower():
                continue
            fn = re.sub(r"[^\w.-]", "_", nm.replace("File:", ""))
            try:
                open(os.path.join(pdir, fn), "wb").write(get(src))
                author = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "")) or "Wikimedia"
                creds.append(f"{fn} — {author} — {lic}")
                got += 1
            except Exception:
                pass
    open(os.path.join(pdir, "CREDITS.txt"), "w").write("\n".join(creds))
    print(f"✓ {got} photos -> {pdir}")
    print("  CREDITS.txt mein license — description mein credit do.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["page", "record", "photos"])
    ap.add_argument("query")
    ap.add_argument("--project")
    ap.add_argument("--n", type=int, default=8)
    a = ap.parse_args()
    if a.action == "page":
        cmd_page(a.query)
    elif a.action == "record":
        cmd_record(a.query)
    else:
        if not a.project:
            sys.exit("--project do")
        cmd_photos(a.query, a.project, a.n)


if __name__ == "__main__":
    main()
