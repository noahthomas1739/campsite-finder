import re, sys, html
sys.path.insert(0, "tools")
from probe import get
for url in sys.argv[1:]:
    st, final, ct, body = get(url)
    print("=" * 80); print(url, st, len(body))
    cal = body.find("id='calendar'")
    rows = re.findall(r"<div class='br'>", body[cal:]) if cal >= 0 else []
    print("calendar at", cal, "rows after", len(rows))
    for m in re.finditer(r"""href=['"]([^'"]*(?:startIdx|calarvdate|Next|next|sitepage)[^'"]*)['"][^>]*>([^<]{0,40})""", body):
        print("  NAV", html.unescape(m.group(1))[:250], "|", m.group(2))
    for m in re.finditer(r"(?i)(next \d+|previous|\d+\s*-\s*\d+\s*of\s*\d+|sites? found|matching)", body):
        print("  TXT", body[max(0,m.start()-120):m.end()+60].replace("\n"," ")[:260])
    for m in re.finditer(r"<form[^>]*>", body):
        print("  FORM", m.group(0)[:250])
    for m in re.finditer(r"<input[^>]*name=['\"](\w+)['\"][^>]*>", body):
        print("  INPUT", m.group(0)[:200])
    for m in re.finditer(r"campgroundDetails\.do\?contractCode=OK&(?:amp;)?parkId=(\d+)", body):
        s = body[max(0, m.start()-200):m.start()]
        print("  OKPARK", m.group(1), re.sub(r"\s+"," ",s[-120:]))
