# campsite-finder

Stop clicking through every campground page. This searches Recreation.gov for
campgrounds around a point a few hours' drive from you, then checks which sites
are open **every night** of your stay. It can limit results to sites with
**electric hookups**.

No dependencies. You only need Python 3.9 or newer.

## Quick start

```bash
git clone <this repo> && cd campsite-finder

# This weekend (Fri -> Sun), within ~2 hours of you, electric sites only
python -m campsite_finder --from "Columbus, OH" --drive-hours 2 --direction east --electric
```

Example output:

```
3 campground(s) with sites open all 2 night(s):

Pine Lake  (104 mi straight-line; Somewhere, PA)
  4 site(s) open  ->  https://www.recreation.gov/camping/campgrounds/123456
    - Loop A site A01: Standard Electric  https://www.recreation.gov/camping/campsites/98765
    ...
```

Click the link and book. Availability changes fast, so book soon after you find a site.

## Grapevine / DFW: everywhere within 2 hours

```bash
python3 -m campsite_finder --from "Grapevine, TX" --electric
```

This searches everything **from your doorstep out to about 2 hours' drive, in every direction**.
Places 30 minutes away count too. Add `--nights 1` for Friday night only, or `--direction east`
to keep only places northeast through southeast of you.

From Grapevine, that covers:

- **State parks:** all 20 Texas State Parks within about 2 hours (table below), plus Lake Murray
  and Lake Texoma State Parks in Oklahoma.
- **Recreation.gov:** every reservable Army Corps of Engineers and other federal campground in
  range, such as those on Lavon, Texoma, Whitney and Jim Chapman lakes (up to 200, nearest first).
- **Campspot:** private RV parks and the city parks that book through Campspot, such as The
  Vineyards (Grapevine) and Hidden Cove (The Colony). The tool reads Campspot's area page for
  each of about 70 towns across North Texas and southern Oklahoma that fall in range
  (`campsite_finder/towns.py`), so it sees campgrounds across the whole area, not only near you.
- **Hipcamp:** private land listings near the same towns (listed with a link, not confirmed open).

Not covered, because they can't be checked online from a script:

- **Loyd Park (Grand Prairie):** its booking site refuses requests from GitHub's servers.
- **Willow Grove Park (Lake Dallas):** books through a form-based site with no readable availability.
- **Lake Park (Lewisville):** reservations by phone or email only.
- **Twin Coves Park (Flower Mound):** no online booking listed.
- **Small city parks** such as Kindley Park (Graham) and Wichita Bend (Wichita Falls): first come,
  first served.

Lake Bob Sandlin, Daingerfield, and Lake O' the Pines are 2¼ hours or more; add
`--drive-hours 2.5` to include them.

A search in every direction loads many pages (about 70 town pages each on Campspot and Hipcamp,
then each Campspot park in range), so it takes several minutes. `--no-private` skips Campspot
and Hipcamp and takes about a minute.

| Direction | State parks |
|---|---|
| East / NE | Lake Tawakoni, Bonham, Purtis Creek, Cooper Lake (both units), Tyler |
| North | Ray Roberts Lake (Isle du Bois, Johnson Branch), Eisenhower (Lake Texoma) |
| West / NW | Lake Mineral Wells, Fort Richardson, Possum Kingdom, Palo Pinto Mountains, Lake Arrowhead |
| South / SW | Cedar Hill, Cleburne, Dinosaur Valley, Lake Whitney, Meridian, Fort Parker |

Mother Neff, Lake Bob Sandlin, and Daingerfield are also in the list. They're just past
2 hours, so they appear with `--drive-hours 2.5`.

## Along a drive

Give the towns on the way in order, and the tool searches everything within `--detour-hours`
(default 1) of that route. Results are listed in trip order. Repeat `--route` to cover alternative
routes in one search. For example, San Antonio to Dallas the weekend after Thanksgiving, either
up I-35 or through the Hill Country:

```bash
python3 -m campsite_finder --electric --start 2026-11-27 --nights 2 --show-sites 50 \
  --route "San Antonio, TX" "New Braunfels, TX" "Austin, TX" "Temple, TX" "Waco, TX" "Dallas, TX" \
  --route "San Antonio, TX" "Blanco, TX" "Johnson City, TX" "Marble Falls, TX" "Lampasas, TX" "Hamilton, TX" "Stephenville, TX" "Dallas, TX"
```

## Run it from GitHub (no computer needed)

The **Find open campsites** workflow (`.github/workflows/update-site.yml`) runs only when you
start it; nothing runs on a schedule. Open the repo's **Actions** tab, pick **Find open
campsites**, click **Run workflow**, and set:

- **Check-in date** (blank means this Friday) and **nights** (blank means through Sunday)
- **Furthest drive in hours** (2) and **direction** (`any`)
- **Electric hookups only** (on) and **private campgrounds** (on; adds several minutes)

When the run finishes (about 8 minutes with private campgrounds, 1 minute without), open it and
the results are in its summary. The search starts from Grapevine; to change that, edit the
`--lat --lon --from` line in the workflow file.

The main ReserveAmerica site often refuses requests from GitHub's servers with "403 Forbidden".
When it does, the tool reads the older Texas and Oklahoma State Parks booking pages instead,
which still answer. Those pages show the next 14 nights, so a stay that ends later than that
can't be checked from GitHub; the results say so instead of calling the parks full.

Pull requests only run the tests.

### Optional web page

`site/index.html` is a page anyone can open to see open sites for the next 14 nights. Tick
**Also publish the GitHub Pages page** when you run the workflow to rebuild it. The first time,
switch Pages on: in the repo, go to **Settings → Pages → Build and deployment → Source** and
choose **GitHub Actions**. Without that, the publish step fails with "Not Found". The page will
be at `https://<owner>.github.io/campsite-finder/`.

## Options

| Flag | Default | Meaning |
|---|---|---|
| `--from "City, ST"` / `--lat --lon` | required | Where you're starting. With both, `--lat --lon` set the point and `--from` only names it |
| `--drive-hours` | 2 | Furthest you're willing to drive. Anything closer counts too |
| `--mph` | 55 | Straight-line miles per hour of driving, used to turn hours into miles |
| `--direction` | any | Only places this way from you: north, ne, east, se, south, sw, west, nw, or `any` |
| `--spread` | 60 | Degrees either side of the direction. 60 means NE through SE for east |
| `--start` | this Friday | Check-in date `YYYY-MM-DD` |
| `--nights` | through Sunday | Number of nights |
| `--electric` | off | Only sites with an electric hookup |
| `--all-site-types` | off | Include horse, group, pavilion, picnic, shelter and cabin sites, which are hidden by default |
| `--max-campgrounds` | 200 | Cap on Recreation.gov campgrounds checked, nearest first |
| `--show-sites` | 5 | Sites listed per campground |
| `--no-state-parks` | off | Skip checking Texas and Oklahoma State Parks |
| `--no-private` | off | Skip private campgrounds (Campspot and Hipcamp) |

The exit code is 0 when something is found and 1 when nothing is, so you can
run it from cron as an alert.

## How it works and its limits

- Geocoding uses OpenStreetMap Nominatim.
- Campground search and availability use the same JSON endpoints that the
  recreation.gov website calls. These endpoints are unofficial and can change.
- "Within 2 hours, east" means within `drive-hours × mph` straight-line miles
  of you, and within `--spread` degrees of due east. This estimates driving
  time; it doesn't use real road routes.
- Electric sites are found from recreation.gov's site type (`STANDARD
  ELECTRIC`, `RV ELECTRIC`, ...).
- **Coverage:** live availability is checked for recreation.gov only. That
  includes federal sites such as National Forests, Army Corps of Engineers
  lakes, and National Parks.
- **Private campgrounds (Campspot):** for each town you search from, the tool reads Campspot's
  area page for the campgrounds near it, then asks Campspot's availability service the same
  question the park page asks in your browser (one park at a time, with a pause). It lists the
  site types with a site open for your whole stay, with nightly price and amp rating. Cabins and
  other lodging are hidden unless you pass `--all-site-types`.
- **Private campgrounds (Hipcamp):** for each town you search from (`--from`, or each
  `--route` stop), the tool reads Hipcamp's town page and lists the private campgrounds in range,
  with rating, starting price, and whether they have electric hookups (`--electric` keeps only
  those). Hipcamp's page doesn't include availability for specific dates, so these are listed
  with a link that opens your dates instead of being confirmed open. Use `--no-private` to skip
  them.
- **Texas and Oklahoma State Parks** book through ReserveAmerica, which has no public API.
  Its campsite search page (`reserveamerica.com/explore/<park>/TX/<id>/campsites`)
  embeds its results as JSON, including each site's type, hookups and nightly
  availability. `campsite_finder/texas.py` reads that JSON, 20 sites per page.
  This is scraping, so it breaks if ReserveAmerica changes its page. When that
  happens, run `python3 tools/capture_reserveamerica.py` to save fresh pages.
  When that site refuses the request (403), `texas.py` reads the older state site instead
  (`texasstateparks.reserveamerica.com` or `okstateparks.reserveamerica.com`): its park page
  lists 25 sites at a time, each with its type, amps and a 14-night calendar.
  `campsite_finder/texas.py` keeps a list of the parks around DFW and Central Texas, plus two in
  Oklahoma. To add one, copy the `parkId=` number from its ReserveAmerica page into `PARKS`
  (with `state="OK"` for Oklahoma).

## Tests

```bash
python -m unittest discover -s tests -t .
```
