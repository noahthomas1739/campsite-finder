"""Temporary: print the structure of booking pages so new providers can be written."""
import json, re, sys, urllib.request, urllib.error, html
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
KEY = re.compile(r"reserv|book|camp|site|park|avail|explore|facilit|api|graphql|json", re.I)

def get(url, accept="text/html,application/json;q=0.9,*/*;q=0.8"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept, "Accept-Language": "en-US"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.geturl(), r.headers.get("content-type", ""), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, e.headers.get("content-type", ""), e.read().decode("utf-8", "replace")
    except Exception as e:
        return None, url, "", repr(e)

def main():
  for url in sys.argv[1:]:
        if url.startswith("RAW:"):
            _, marker, url = url.split("|", 2) if "|" in url else ("", "", url[4:])
            st, final, ct, body = get(url)
            print("=" * 100)
            print("RAW", url, "->", st, len(body))
            i = body.find(marker) if marker else 0
            print(body[max(0, i - 4000): i + 16000])
            continue
        st, final, ct, body = get(url)
        print("=" * 100)
        print(url, "->", st, final, ct, len(body))
        t = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
        print("TITLE:", t and html.unescape(t.group(1).strip())[:200])
        links = sorted(set(re.findall(r'(?:href|src|action)\s*=\s*["\']([^"\']+)', body)))
        for l in links:
            if KEY.search(l) and not l.endswith((".png", ".jpg", ".svg", ".css", ".woff2", ".ico", ".gif")):
                print("  LINK", l[:220])
        for sid in re.findall(r'<script[^>]*id="([^"]+)"', body):
            print("  SCRIPT id", sid)
        urls = sorted(set(re.findall(r'https?://[A-Za-z0-9.-]+/[A-Za-z0-9_./?=&%-]*(?:api|reserv|avail|book)[A-Za-z0-9_./?=&%-]*', body)))
        for u in urls[:60]:
            print("  URL", u[:220])
        if "json" in ct:
            print("  JSON:", body[:3000])
        else:
            text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
            text = re.sub(r"<[^>]+>", " ", text)
            text = re.sub(r"\s+", " ", html.unescape(text))
            print("  TEXT:", text[:1500])

if __name__ == '__main__':
    main()
