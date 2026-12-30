"""Texas and Oklahoma State Parks, booked through ReserveAmerica.

There's no public API, but ReserveAmerica's campsite search page embeds its results
as JSON (<script id="initialState">): every site with its type, loop, hookups and a
night-by-night availabilityGrid starting at the arrival date. Results come 20 per
page, selected with ?pageNumber=N (0-based).

Park IDs come from the parkId= parameter on each park's ReserveAmerica page.
Coordinates are approximate park locations, used only for distance filtering.

www.reserveamerica.com often refuses requests from data centers (such as GitHub's
servers) with 403 Forbidden. The older state sites (texasstateparks.reserveamerica.com,
okstateparks.reserveamerica.com) still answer there, so when the main page is refused the
tool reads the older park page instead: a list of sites with type and amps, and a
two-week calendar ("A" = available) starting today, 25 sites per page. That covers stays
that end within the next 14 nights; anything later still needs the main page.
"""

from __future__ import annotations

import html as htmllib
import http.cookiejar
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import date, timedelta
from string import capwords

from .filters import is_specialty

BASE = "https://www.reserveamerica.com"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}
MAX_PAGES = 15  # safety cap; the biggest park here has ~7 pages of 20 sites
LEGACY_HOSTS = {"TX": "https://texasstateparks.reserveamerica.com",
                "OK": "https://okstateparks.reserveamerica.com"}
LEGACY_PAGE_SIZE = 25
LEGACY_MAX_PAGES = 20


@dataclass
class StatePark:
    name: str
    slug: str
    park_id: int
    lat: float
    lon: float
    notes: str = ""
    state: str = "TX"

    def url(self, check_in=None, nights=None):
        url = f"{BASE}/explore/{self.slug}/{self.state}/{self.park_id}/campsites"
        if check_in:
            url += "?" + urllib.parse.urlencode({"arrivalDate": check_in.isoformat(), "lengthOfStay": nights})
        return url


@dataclass
class StateParkSite:
    name: str
    loop: str
    site_type: str
    electric_amps: str = ""
    rate: str = ""


@dataclass
class StateParkResult:
    park: StatePark
    distance_mi: float
    off_route_mi: float | None = None
    sites: list = field(default_factory=list)
    error: str | None = None


# Within roughly 2-2.5 hours of Dallas-Fort Worth. East / northeast first.
PARKS = [
    StatePark("Lake Tawakoni State Park", "lake-tawakoni-state-park", 1200120, 32.84, -95.99,
              notes="full hookup + electric sites"),
    StatePark("Purtis Creek State Park", "purtis-creek-state-park", 1200122, 32.35, -95.99,
              notes="electric sites; small no-wake fishing lake"),
    StatePark("Cooper Lake State Park - South Sulphur", "cooper-lake-state-park-south-sulphur", 1200116, 33.27, -95.64,
              notes="50-amp electric sites"),
    StatePark("Cooper Lake State Park - Doctors Creek", "cooper-lake-state-park-doctors-creek", 1200115, 33.33, -95.71),
    StatePark("Tyler State Park", "tyler-state-park", 1200125, 32.48, -95.29,
              notes="full hookup + water/electric (50-amp) sites"),
    StatePark("Lake Bob Sandlin State Park", "lake-bob-sandlin-state-park", 1200119, 33.05, -95.00,
              notes="electric sites"),
    StatePark("Daingerfield State Park", "daingerfield-state-park", 1200117, 33.01, -94.70,
              notes="full hookup sites"),
    StatePark("Bonham State Park", "bonham-state-park", 1200112, 33.55, -96.14,
              notes="electric, tent-only electric and full hookup sites"),
    # Central Texas / Hill Country, for trips between San Antonio, Austin and DFW.
    StatePark("Guadalupe River State Park", "guadalupe-river-state-park", 1200059, 29.86, -98.50,
              notes="river swimming, cypress-lined banks"),
    StatePark("Blanco State Park", "blanco-state-park", 1200053, 30.09, -98.43,
              notes="small park on the Blanco River in town"),
    StatePark("Pedernales Falls State Park", "pedernales-falls-state-park", 1200068, 30.31, -98.25,
              notes="limestone falls on the Pedernales River"),
    StatePark("Inks Lake State Park", "inks-lake-state-park", 1200062, 30.74, -98.37,
              notes="pink granite shoreline, many lakefront sites"),
    StatePark("Enchanted Rock State Natural Area", "enchanted-rock-state-natural-area", 1200056, 30.50, -98.82,
              notes="granite dome; tent sites only, no electric"),
    StatePark("Colorado Bend State Park", "colorado-bend-state-park", 1200055, 31.02, -98.44,
              notes="Gorman Falls; primitive riverside sites, no electric"),
    StatePark("McKinney Falls State Park", "mckinney-falls-state-park", 1200066, 30.18, -97.72,
              notes="waterfalls on Onion Creek, inside Austin"),
    StatePark("Lockhart State Park", "lockhart-state-park", 1200040, 29.85, -97.70),
    StatePark("Palmetto State Park", "palmetto-state-park", 1200043, 29.59, -97.58,
              notes="palms and swamp on the San Marcos River"),
    StatePark("Bastrop State Park", "bastrop-state-park", 1200052, 30.11, -97.29,
              notes="Lost Pines forest"),
    StatePark("Buescher State Park", "buescher-state-park", 1200054, 30.04, -97.16,
              notes="Lost Pines, small lake"),
    StatePark("Government Canyon State Natural Area", "government-canyon-state-natural-area", 1200058,
              29.55, -98.76, notes="San Antonio; walk-in sites, weekends only"),
    StatePark("Garner State Park", "garner-state-park", 1200057, 29.60, -99.74,
              notes="Frio River; far west of San Antonio"),
    StatePark("Lost Maples State Natural Area", "lost-maples-state-natural-area", 1200064, 29.81, -99.57,
              notes="fall color; far west of San Antonio"),
    # North, west and south of DFW (use --direction any, or north/west/south).
    StatePark("Lake Arrowhead State Park", "lake-arrowhead-state-park", 1200099, 33.76, -98.39,
              notes="electric sites; near Wichita Falls"),
    StatePark("Fort Richardson State Park", "fort-richardson-state-park-hist-site-and-trailway", 1200098,
              33.20, -98.16, notes="electric + full hookup sites; Jacksboro"),
    StatePark("Lake Mineral Wells State Park", "lake-mineral-wells-state-park-and-trailway", 1200101,
              32.82, -98.04, notes="electric sites; often fills up"),
    StatePark("Possum Kingdom State Park", "possum-kingdom-state-park", 1200107, 32.87, -98.56,
              notes="electric + water sites, clear lake"),
    StatePark("Palo Pinto Mountains State Park", "palo-pinto-mountains-sp", 1200106, 32.60, -98.52,
              notes="newest Texas state park (opened March 2026)"),
    StatePark("Cleburne State Park", "cleburne-state-park", 1200093, 32.26, -97.55,
              notes="electric + full hookup sites"),
    StatePark("Dinosaur Valley State Park", "dinosaur-valley-state-park", 1200095, 32.25, -97.82,
              notes="electric sites; Glen Rose"),
    StatePark("Meridian State Park", "meridian-state-park", 1200103, 31.89, -97.70,
              notes="electric + full hookup sites"),
    StatePark("Lake Whitney State Park", "lake-whitney-state-park", 1200102, 31.93, -97.36,
              notes="electric + full hookup sites"),
    StatePark("Fort Parker State Park", "fort-parker-state-park", 1200097, 31.60, -96.53,
              notes="electric sites; near Mexia"),
    StatePark("Mother Neff State Park", "mother-neff-state-park", 1200104, 31.32, -97.47,
              notes="electric sites; just past 2 hours"),
    StatePark("Ray Roberts Lake State Park - Isle du Bois", "ray-roberts-lake-state-park-isle-du-bois", 1200123,
              33.36, -97.01, notes="30-amp electric sites"),
    StatePark("Ray Roberts Lake State Park - Johnson Branch", "ray-roberts-lake-state-park-johnson-branch", 1200124,
              33.43, -97.12, notes="electric, water-only and primitive sites"),
    StatePark("Cedar Hill State Park", "cedar-hill-state-park", 1200114, 32.62, -96.98,
              notes="Joe Pool Lake, inside DFW"),
    StatePark("Eisenhower State Park", "eisenhower-state-park", 1200118, 33.81, -96.61,
              notes="Lake Texoma, north of DFW"),
    # Oklahoma State Parks, same booking system (contract code OK).
    StatePark("Lake Murray State Park (OK)", "lake-murray-state-park", 1260040, 34.07, -97.10,
              notes="Ardmore, OK", state="OK"),
    StatePark("Lake Texoma State Park (OK)", "lake-texoma-state-park", 1260027, 33.99, -96.64,
              notes="Kingston, OK", state="OK"),
]


def parse_search_page(page_html):
    """The searchResults object embedded in a ReserveAmerica campsite search page."""
    m = re.search(r'<script[^>]*id="initialState"[^>]*>(.*?)</script>', page_html, re.S)
    if not m:
        raise ValueError("ReserveAmerica page had no initialState data (blocked, or the page changed)")
    return json.loads(m.group(1))["backend"]["productSearch"]["searchResults"]


def _attribute(record, name):
    for attr in (record.get("details") or {}).get("attributes") or []:
        if attr.get("name") == name:
            values = attr.get("value") or []
            return str(values[0]) if values else ""
    return ""


def is_electric(record):
    group = (record.get("prodGrpName") or "").lower()
    if "electric" in group or "full hookup" in group:
        return "non" not in group
    # Other campsite groups (e.g. "Campsite with Water") can still list an amp rating.
    amps = _attribute(record, "Electricity Hookup")
    return "campsite" in group and amps not in ("", "0", "N", "No")


def is_open(record, check_in, check_out):
    """Available for every night from check_in up to check_out."""
    grid = {g.get("date"): g.get("status") for g in record.get("availabilityGrid") or []}
    nights = [(check_in + timedelta(days=i)).isoformat() for i in range((check_out - check_in).days)]
    return all(grid.get(n) == "AVAILABLE" for n in nights)


def open_sites(records, check_in, check_out, electric_only=False, standard_only=True):
    sites = []
    for r in records:
        if (r.get("prodInfo") or {}).get("typeOfUse") != "NIGHTLY":
            continue
        if standard_only and is_specialty(r.get("prodGrpName")):
            continue
        if electric_only and not is_electric(r):
            continue
        if not is_open(r, check_in, check_out):
            continue
        details = r.get("details") or {}
        sites.append(StateParkSite(
            name=r.get("name", ""),
            loop=capwords(details.get("loopName") or ""),
            site_type=r.get("prodGrpName", ""),
            electric_amps=_attribute(r, "Electricity Hookup"),
            rate=details.get("ratesStartingFrom") or "",
        ))
    return sites


def _fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=40) as resp:
        return resp.read().decode("utf-8", "replace")


def _refused(e):
    """The main site turned us away (403 page, or a page without its data)."""
    return (isinstance(e, urllib.error.HTTPError) and e.code == 403) or \
        (isinstance(e, ValueError) and "initialState" in str(e))


def available_sites(park, check_in, check_out, electric_only=False, standard_only=True, fetch=None, delay=1.0,
                    legacy=None):
    """Sites open every night of the stay. Falls back to the older state site when the main
    site refuses the request and the stay fits in its two-week calendar."""
    try:
        return _available_sites(park, check_in, check_out, electric_only, standard_only, fetch, delay)
    except Exception as e:
        if not _refused(e):
            raise
        sites = (legacy or legacy_sites)(park)
        start, days = sites.window
        if check_in < start or check_out > start + timedelta(days=days):
            raise ValueError(f"{e} (the backup page only covers {start:%b %d} to "
                             f"{start + timedelta(days=days - 1):%b %d})") from e
        nights = [(check_in + timedelta(days=i)).isoformat() for i in range((check_out - check_in).days)]
        return [s.site for s in sites
                if (not standard_only or not is_specialty(s.site.site_type))
                and (not electric_only or s.electric)
                and all(n in s.open_nights for n in nights)]


def _available_sites(park, check_in, check_out, electric_only=False, standard_only=True, fetch=None, delay=1.0):
    fetch = fetch or _fetch
    nights = (check_out - check_in).days
    base = park.url(check_in, nights)
    sites, page = [], 0
    while page < MAX_PAGES:
        results = parse_search_page(fetch(f"{base}&pageNumber={page}"))
        found = open_sites(results.get("records") or [], check_in, check_out, electric_only, standard_only)
        # The summary says whether anything at all is open for the stay; if not (and the
        # first page agrees), don't fetch the rest.
        if page == 0 and not found and (results.get("summary") or {}).get("atLeastOneSiteAvailable") is False:
            return []
        sites.extend(found)
        page += 1
        if page >= (results.get("totalPages") or 0):
            break
        time.sleep(delay)
    return sites


def site_nights(park, start, days, standard_only=True, fetch=None, delay=1.0, legacy=None):
    """Every nightly site with at least one open night in the `days` nights from start,
    as (StateParkSite, electric, [open ISO dates]). One pass over all result pages:
    each record's availabilityGrid covers about two weeks from the arrival date."""
    try:
        return _site_nights(park, start, days, standard_only, fetch, delay)
    except Exception as e:
        if not _refused(e):
            raise
        window = {(start + timedelta(days=i)).isoformat() for i in range(days)}
        out = []
        for s in (legacy or legacy_sites)(park):
            if standard_only and is_specialty(s.site.site_type):
                continue
            nights = sorted(n for n in s.open_nights if n in window)
            if nights:
                out.append((s.site, s.electric, nights))
        return out


def _site_nights(park, start, days, standard_only=True, fetch=None, delay=1.0):
    fetch = fetch or _fetch
    window = [(start + timedelta(days=i)).isoformat() for i in range(days)]
    base = park.url(start, 1)
    out, page = [], 0
    while page < MAX_PAGES:
        results = parse_search_page(fetch(f"{base}&pageNumber={page}"))
        for r in results.get("records") or []:
            if (r.get("prodInfo") or {}).get("typeOfUse") != "NIGHTLY":
                continue
            if standard_only and is_specialty(r.get("prodGrpName")):
                continue
            grid = {g.get("date"): g.get("status") for g in r.get("availabilityGrid") or []}
            open_nights = [d for d in window if grid.get(d) == "AVAILABLE"]
            if not open_nights:
                continue
            details = r.get("details") or {}
            site = StateParkSite(
                name=r.get("name", ""),
                loop=capwords(details.get("loopName") or ""),
                site_type=r.get("prodGrpName", ""),
                electric_amps=_attribute(r, "Electricity Hookup"),
                rate=details.get("ratesStartingFrom") or "",
            )
            out.append((site, is_electric(r), open_nights))
        page += 1
        if page >= (results.get("totalPages") or 0):
            break
        time.sleep(delay)
    return out


# --- Older ReserveAmerica state sites (backup when www.reserveamerica.com refuses) ---

@dataclass
class LegacySite:
    site: StateParkSite
    electric: bool
    open_nights: set


class LegacySites(list):
    """LegacySite list with .window = (first night, number of nights) of the calendar."""
    window = (date.min, 0)


def legacy_url(park, start_idx=0):
    host = LEGACY_HOSTS[park.state]
    q = f"contractCode={park.state}&parkId={park.park_id}"
    if start_idx:
        return f"{host}/campsitePaging.do?{q}&startIdx={start_idx}"
    return f"{host}/camping/{park.slug}/r/campgroundDetails.do?{q}"


def _rows(section):
    return re.split(r"<div class='br'>", section)[1:]


def parse_legacy_page(page_html, today=None):
    """(sites on this page as LegacySite, total sites, (first night, nights) of the calendar)."""
    cal_at = page_html.find("id='calendar'")
    list_at = page_html.find("id='shoppingitems'")
    if cal_at < 0 or list_at < 0:
        raise ValueError("ReserveAmerica park page had no site calendar (blocked, or the page changed)")
    total = re.search(r"id='resulttotal(?:_dr)?_top'>(\d+)<", page_html)
    total = int(total.group(1)) if total else 0

    info = {}
    list_part = page_html[list_at:cal_at] if list_at < cal_at else page_html[list_at:]
    for row in _rows(list_part):
        sid = re.search(r"id='div(\d+)'", row)
        if not sid:
            continue
        name = re.search(r"class='siteListLabel'><a[^>]*>([^<]*)</a>", row)
        cells = [htmllib.unescape(c).strip() for c in re.findall(r"<div class='td'>([^<]*)</div>", row)]
        amps = re.search(r"alt='Electric Hookup available: (\d+) amp'", row)
        info[sid.group(1)] = (name.group(1).strip() if name else "", cells, amps.group(1) if amps else "")

    days = [int(d) for d in re.findall(r"id='day\d+date'>(\d+)<", page_html[cal_at:])]
    start = _calendar_start(days, today or date.today())
    sites = LegacySites()
    sites.window = (start, len(days))
    cal_part = page_html[cal_at:list_at] if cal_at < list_at else page_html[cal_at:]
    for row in _rows(cal_part):
        sid = re.search(r"siteId=(\d+)", row)
        if not sid or sid.group(1) not in info:
            continue
        name, cells, amps = info[sid.group(1)]
        loop = cells[0] if cells else ""
        site_type = cells[1] if len(cells) > 1 else ""
        open_nights = set()
        for m, d, y in re.findall(r"class='td status a[^']*'><a [^>]*arvdate=(\d+)/(\d+)/(\d{4})", row):
            open_nights.add(date(int(y), int(m), int(d)).isoformat())
        t = site_type.lower()
        electric = (("electric" in t or "full hookup" in t) and "non" not in t) or bool(amps)
        sites.append(LegacySite(StateParkSite(name=name, loop=capwords(loop), site_type=site_type,
                                              electric_amps=amps), electric, open_nights))
    return sites, total, sites.window


def _calendar_start(days, today):
    """The calendar's first column as a date: the day of month nearest today that matches."""
    if not days:
        return today
    for delta in (0, -1, 1, -2, 2):
        d = today + timedelta(days=delta)
        if d.day == days[0]:
            return d
    return today


def legacy_sites(park, fetch=None, delay=1.0, today=None):
    """Every site on the older state site, with its open nights in the two-week calendar."""
    if fetch is None:
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

        def fetch(url):  # one session: the paging pages depend on its cookie
            with opener.open(urllib.request.Request(url, headers=HEADERS), timeout=40) as resp:
                return resp.read().decode("utf-8", "replace")

    out = LegacySites()
    sites, total, out.window = parse_legacy_page(fetch(legacy_url(park)), today)
    out.extend(sites)
    idx = LEGACY_PAGE_SIZE
    while idx < total and idx < LEGACY_PAGE_SIZE * LEGACY_MAX_PAGES:
        time.sleep(delay)
        more, _, _ = parse_legacy_page(fetch(legacy_url(park, idx)), today)
        if not more:
            break
        out.extend(more)
        idx += LEGACY_PAGE_SIZE
    return out
