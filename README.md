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

- **Texas State Parks:** all 20 within about 2 hours (table below).
- **Recreation.gov:** every reservable Army Corps of Engineers and other federal campground in
  range, such as those on Lavon, Texoma, Whitney and Jim Chapman lakes (up to 200, nearest first).
- **Campspot:** private RV parks and the city parks that book through Campspot, such as The
  Vineyards (Grapevine) and Hidden Cove (The Colony). The tool reads Campspot's area page for
  each of about 70 towns across North Texas and southern Oklahoma that fall in range
  (`campsite_finder/towns.py`), so it sees campgrounds across the whole area, not only near you.
- **Hipcamp:** private land listings near the same towns (listed with a link, not confirmed open).

Not covered: parks with their own booking systems, such as Loyd Park (Grand Prairie) and
Oklahoma state parks like Lake Murray. Lake Bob Sandlin, Daingerfield, and Lake O' the Pines
are 2¼ hours or more; add `--drive-hours 2.5` to include them.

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

## Web page (GitHub Pages)

`site/index.html` is a page anyone can open to see open sites without running anything. A
scheduled GitHub Actions job (`.github/workflows/update-site.yml`) runs every 6 hours. It checks
every campground within about 2 hours of Grapevine, in all directions, for the next 14 nights,
using `python -m campsite_finder.snapshot`. It then publishes the page together with the results
(`data.json`). On the page, visitors pick the arrival night, number of nights, direction, maximum
distance, and whether to show electric sites only.

The page has never published yet: every run so far stopped at the deploy step with "Not Found",
which is what GitHub says when Pages isn't switched on. One-time setup: in the repo, go to **Settings → Pages → Build and deployment → Source** and
choose **GitHub Actions**. Then open the **Actions** tab, pick **Update campsite page**, and click
**Run workflow**. The page will be at `https://<owner>.github.io/campsite-finder/`.

To change the starting point or distance, edit the `snapshot` command in the workflow file.

Texas State Parks (ReserveAmerica) refuse requests from GitHub's servers with "403 Forbidden",
so the page can't show state parks; it shows Recreation.gov campgrounds. Run the tool on your
own computer to check state parks.

A pull request that changes the code also runs the tests and this weekend's full search
(electric sites, 2 hours of Grapevine, every direction). The results are in the run's summary on
the Actions tab. Pull requests never publish the page.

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
| `--no-state-parks` | off | Skip checking Texas State Parks |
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
  them. - **Texas State Parks** book through ReserveAmerica, which has no public API.
  Its campsite search page (`reserveamerica.com/explore/<park>/TX/<id>/campsites`)
  embeds its results as JSON, including each site's type, hookups and nightly
  availability. `campsite_finder/texas.py` reads that JSON, 20 sites per page.
  This is scraping, so it breaks if ReserveAmerica changes its page. When that
  happens, run `python3 tools/capture_reserveamerica.py` to save fresh pages.
  `campsite_finder/texas.py` keeps a list of the parks around DFW and Central Texas. To
  add one, copy the `parkId=` number from its ReserveAmerica page into `PARKS`.

## Tests

```bash
python -m unittest discover -s tests -t .
```
