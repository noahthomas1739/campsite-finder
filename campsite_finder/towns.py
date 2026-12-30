"""Towns spread across North Texas and southern Oklahoma, for the private-campground lookups.

Campspot's area pages and Hipcamp's town pages only list campgrounds near one town, so a
search around one starting point would only see the private campgrounds next door. In a
radius search the tool also reads the pages for every town here that falls inside the
search area, so private campgrounds (and city parks that book through Campspot, such as
The Vineyards in Grapevine and Hidden Cove in The Colony) are found across the whole area.

The list covers about 2.5 hours' drive of Dallas-Fort Worth in every direction, with no
point in that circle more than about 30 miles from a listed town. Coordinates are
approximate town centres, used only to decide which towns are in range.
"""

TOWNS = [
    # Dallas-Fort Worth
    ("Grapevine, TX", 32.934, -97.078),
    ("Lewisville, TX", 33.046, -96.994),
    ("The Colony, TX", 33.089, -96.886),
    ("Denton, TX", 33.215, -97.133),
    ("McKinney, TX", 33.198, -96.640),
    ("Dallas, TX", 32.777, -96.797),
    ("Fort Worth, TX", 32.755, -97.331),
    ("Grand Prairie, TX", 32.746, -96.997),
    ("Rockwall, TX", 32.931, -96.459),
    ("Waxahachie, TX", 32.387, -96.849),
    ("Cleburne, TX", 32.348, -97.387),
    ("Weatherford, TX", 32.759, -97.797),
    ("Decatur, TX", 33.234, -97.586),
    # North and into Oklahoma (Lake Texoma)
    ("Gainesville, TX", 33.626, -97.133),
    ("Sherman, TX", 33.636, -96.609),
    ("Denison, TX", 33.756, -96.537),
    ("Pottsboro, TX", 33.760, -96.669),
    ("Marietta, OK", 33.937, -97.117),
    ("Ardmore, OK", 34.174, -97.144),
    ("Kingston, OK", 33.999, -96.720),
    ("Durant, OK", 33.994, -96.371),
    ("Madill, OK", 34.090, -96.772),
    ("Tishomingo, OK", 34.236, -96.679),
    ("Atoka, OK", 34.386, -96.128),
    ("Healdton, OK", 34.233, -97.488),
    ("Waurika, OK", 34.170, -97.996),
    # Northeast
    ("Bonham, TX", 33.577, -96.179),
    ("Greenville, TX", 33.138, -96.111),
    ("Paris, TX", 33.661, -95.556),
    ("Sulphur Springs, TX", 33.139, -95.601),
    ("Cooper, TX", 33.374, -95.689),
    ("Mount Pleasant, TX", 33.157, -94.968),
    ("Clarksville, TX", 33.611, -95.053),
    ("Hugo, OK", 34.011, -95.510),
    # East
    ("Terrell, TX", 32.736, -96.275),
    ("Emory, TX", 32.874, -95.766),
    ("Canton, TX", 32.557, -95.863),
    ("Quitman, TX", 32.796, -95.451),
    ("Mineola, TX", 32.663, -95.488),
    ("Tyler, TX", 32.351, -95.301),
    ("Winnsboro, TX", 32.957, -95.290),
    # Southeast
    ("Mabank, TX", 32.366, -96.101),
    ("Athens, TX", 32.205, -95.855),
    ("Corsicana, TX", 32.095, -96.469),
    ("Fairfield, TX", 31.725, -96.165),
    ("Palestine, TX", 31.762, -95.631),
    ("Mexia, TX", 31.680, -96.482),
    # South
    ("Hillsboro, TX", 32.011, -97.130),
    ("Whitney, TX", 31.952, -97.321),
    ("Waco, TX", 31.549, -97.147),
    ("Clifton, TX", 31.782, -97.577),
    ("Glen Rose, TX", 32.234, -97.755),
    ("Granbury, TX", 32.442, -97.794),
    ("Meridian, TX", 31.923, -97.656),
    ("Temple, TX", 31.098, -97.343),
    # Southwest and west
    ("Stephenville, TX", 32.221, -98.202),
    ("Hico, TX", 31.983, -98.033),
    ("Mineral Wells, TX", 32.808, -98.113),
    ("Graford, TX", 32.938, -98.246),
    ("Strawn, TX", 32.551, -98.498),
    ("Breckenridge, TX", 32.756, -98.902),
    ("Eastland, TX", 32.402, -98.818),
    # Northwest
    ("Bridgeport, TX", 33.210, -97.754),
    ("Jacksboro, TX", 33.219, -98.159),
    ("Graham, TX", 33.107, -98.590),
    ("Bowie, TX", 33.559, -97.849),
    ("Nocona, TX", 33.787, -97.726),
    ("Wichita Falls, TX", 33.914, -98.493),
    ("Archer City, TX", 33.596, -98.626),
]


def towns_in(in_range):
    """Names of the listed towns that pass in_range(lat, lon)."""
    return [name for name, lat, lon in TOWNS if in_range(lat, lon)]
