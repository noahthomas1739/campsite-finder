import re, sys, html, http.cookiejar, urllib.request
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u):
    r = op.open(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=40)
    return r.status, r.read().decode("utf-8", "replace")
for u in sys.argv[1:]:
    st, b = get(u)
    print("=" * 80); print(u, st, len(b))
    for k in ("resultNext_top", "campsitePaging", "Paging.do"):
        for m in list(re.finditer(re.escape(k), b))[:2]:
            print("  ", k, "::", b[max(0, m.start()-300):m.start()+400].replace("\n", " "))
    days = re.findall(r"id='day\d+date'>(\d+)<", b)
    print("  days", days)
    for m in re.finditer(r"aria-label='A, A for ([^']+)'", b):
        pass
    print("  avail cells", len(re.findall(r"class='td status a", b)), "R cells", len(re.findall(r"class='td status r", b)))
    print("  status classes", sorted(set(re.findall(r"class='td status ([a-z]+)", b))))
    tot = re.search(r"id='resulttotal_dr_top'>(\d+)<", b); print("  total", tot and tot.group(1))
