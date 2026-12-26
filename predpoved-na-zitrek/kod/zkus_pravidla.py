"""Věty se známým stupněm. Zítřek je Wednesday. Spouští se před každým čtením."""
from pravidla import stupen
V = [("WAS", "fair to-night and Wednesday", 0), ("WAS", "rain to-night; Wednesday fair and colder", 0), ("WAS", "rain to-night and Wednesday", 2),
 ("WAS", "rain to-night and probably Wednesday", 1), ("WAS", "showers to-night or Wednesday", 1), ("WAS", "probably rain to-night and Wednesday", 1),
 ("WAS", "threatening weather to-night, fair Wednesday", 0), ("WAS", "threatening weather to-night and Wednesday", 1), ("WAS", "rain to-night, probably clearing Wednesday morning", 1),
 ("WAS", "fair to-night, showers Wednesday", 2), ("WAS", "fair to-night; Wednesday increasing cloudiness, followed by showers Wednesday night", 0),
 ("WAS", "fair to-night; Wednesday increasing cloudiness, followed by showers beginning Wednesday afternoon or night", 2), ("WAS", "fair to-night and Wednesday; Thursday showers", 0),
 ("WAS", "local thundershowers this afternoon; fair to-night and Wednesday", 0), ("WAS", "generally fair to-night and Wednesday, preceded by thundershowers this afternoon", 0),
 ("WAS", "snow to-night and; Wednesday; fresh east winds", 2), ("WAS", "rain to-night", 9), ("MD", "fair to-night; Wednesday showers in west portion", 0),
 ("MD", "fair to-night; Wednesday showers in central and west portions", 2), ("ENY", "fair on the coast, snow in the interior to-night and Wednesday", 0),
 ("ENY", "cloudy to-night; Wednesday snow in north and rain in south portion", 2), ("OH", "fair to-night and Wednesday, except snow along the lake", 2),
 ("OH", "fair to-night; Wednesday fair in northern, showers in southern portion", 0), ("VA", "fair to-night and Wednesday, except snow in extreme west portion", 0),
 ("WNY", "partly cloudy to-night; Wednesday cloudy, followed by showers in west portion", 2), ("NJ", "rain to-night. Wednesday clearing, colder", 1),
 ("EPA", "snow in northern, rain in southern portion to-night and Wednesday", 2), ("EPA", "partly cloudy to-night and Wednesday, with snow flurries in northern portion", 0),
 ("WAS", "fair to-night; increasing cloudiness Wednesday; probably showers by Wednesday night", 1), ("WAS", "rain to-night, probably ending Wednesday morning", 1),
 ("WAS", "local rains and probably thunder-storms to-night and Wednesday morning", 2), ("WAS", "cloudy, probably followed by rain late to-night and Wednesday", 1),
 ("EPA", "fair to-night and Wednesday, except snow i northern portion", 0), ("OH", "showers to-night, and in castern portion Wednesday", 1),
 ("WAS", "rain probable to-night and Wednesday", 1), ("WAS", "cloudy, showery weather to-night and Wednesday", 2),
 ("EPA", "partly cloudy to-night and Wednesday, possibly showers Wednesday in northern and western portions", 0), ("NJ", "partly cloudy to-night and Wednesday, showers Wednesday afternoon or night in northern portion", 0),
 ("OH", "fair to-night and Wednesday, except snow along northeast lake shore, colder to-night", 2), ("WNY", "partly cloudy with snow to-night and near the lakes Wednesday", 2),
 ("WAS", "fair to-night, followed by mostly cloudy Wednesday; somewhat cooler", 0), ("WAS", "mostly cloudy to-night and Wednesday with some likelihood of showers", 1)]
ch = [(o, t, g, stupen(o, t, 2)[0]) for o, t, g in V if stupen(o, t, 2)[0] != g]
print(len(V) - len(ch), "z", len(V)); [print("CHYBA", *c) for c in ch]; raise SystemExit(bool(ch))
