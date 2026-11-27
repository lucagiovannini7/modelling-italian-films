# -*- coding: utf-8 -*-
"""Auto-fill verdict/canonical in gazetteer_review.csv.
Conservative: anything not confidently recognised is left blank for human review."""
import csv, re, sys, unicodedata
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import GAZ_REVIEW
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else GAZ_REVIEW

# ---------------------------------------------------------------- real places
COUNTRIES = """afghanistan albania algeria angola argentina armenia australia austria azerbaijan
bahamas bahrain bangladesh barbados belarus belgium belize benin bhutan bolivia bosnia botswana
brazil bulgaria burma burundi cambodia cameroon canada chad chile china colombia congo
costa rica croatia cuba cyprus czechoslovakia czech republic denmark dominican republic ecuador
egypt el salvador england eritrea estonia ethiopia fiji finland france gabon gambia georgia
germany ghana greece grenada guatemala guinea guyana haiti holland honduras hungary iceland
india indonesia iran iraq ireland israel italy ivory coast jamaica japan jordan kazakhstan kenya
korea north korea south korea kosovo kuwait laos latvia lebanon liberia libya lithuania
luxembourg macedonia madagascar malawi malaysia mali malta mauritania mexico moldova monaco
mongolia montenegro morocco mozambique myanmar namibia nepal netherlands new zealand nicaragua
niger nigeria north vietnam northern ireland norway oman pakistan palestine panama paraguay peru
philippines poland portugal prussia qatar romania russia rwanda saudi arabia scotland senegal
serbia sierra leone singapore slovakia slovenia somalia south africa south vietnam soviet union
spain sri lanka sudan suriname swaziland sweden switzerland syria taiwan tajikistan tanzania
thailand tibet togo trinidad tunisia turkey turkmenistan uganda ukraine united kingdom
united states united states of america uruguay uzbekistan venezuela vietnam wales yemen
yugoslavia zaire zambia zimbabwe ussr usa uk persia siam rhodesia""".split("\n")
COUNTRIES = {c.strip() for line in COUNTRIES for c in line.split("  ") if c.strip()}
COUNTRIES = {w.strip() for w in " ".join(COUNTRIES).split() } | {
 "costa rica","dominican republic","el salvador","ivory coast","new zealand","north korea",
 "south korea","north vietnam","south vietnam","northern ireland","saudi arabia","sierra leone",
 "soviet union","south africa","sri lanka","united kingdom","united states","czech republic",
 "united states of america","great britain","britain","trinidad and tobago"}

US_STATES = {"alabama","alaska","arizona","arkansas","california","colorado","connecticut",
 "delaware","florida","georgia","hawaii","idaho","illinois","indiana","iowa","kansas","kentucky",
 "louisiana","maine","maryland","massachusetts","michigan","minnesota","mississippi","missouri",
 "montana","nebraska","nevada","new hampshire","new jersey","new mexico","new york state",
 "north carolina","north dakota","ohio","oklahoma","oregon","pennsylvania","rhode island",
 "south carolina","south dakota","tennessee","texas","utah","vermont","virginia","washington",
 "west virginia","wisconsin","wyoming","puerto rico","district of columbia"}

CITIES = {"new york","new york city","los angeles","chicago","boston","miami","dallas","houston",
 "philadelphia","phoenix","san francisco","san diego","san antonio","seattle","denver","detroit",
 "atlanta","baltimore","pittsburgh","cleveland","portland","memphis","nashville","minneapolis",
 "milwaukee","sacramento","albuquerque","tucson","las vegas","vegas","reno","honolulu","anchorage",
 "new orleans","kansas city","st. louis","saint louis","salt lake city","oklahoma city","omaha",
 "tulsa","wichita","buffalo","rochester","albany","trenton","newark","hartford","providence",
 "charleston","richmond","norfolk","orlando","tampa","jacksonville","austin","el paso","fort worth",
 "long beach","oakland","fresno","bakersfield","santa barbara","santa monica","malibu","pasadena",
 "beverly hills","palm springs","palm beach","miami beach","atlantic city","coney island",
 "cincinnati","columbus","indianapolis","louisville","birmingham","montgomery","jackson","mobile",
 "savannah","tallahassee","boise","cheyenne","helena","bismarck","fargo","sioux falls","des moines",
 "springfield","dodge city","laredo","galveston","amarillo","lubbock","santa fe","aspen","vail",
 "london","paris","berlin","rome","madrid","barcelona","lisbon","amsterdam","brussels","vienna",
 "prague","budapest","warsaw","moscow","st. petersburg","saint petersburg","kiev","istanbul",
 "athens","dublin","edinburgh","glasgow","manchester","liverpool","birmingham","oxford","cambridge",
 "geneva","zurich","milan","naples","venice","florence","turin","palermo","genoa","bologna",
 "munich","hamburg","frankfurt","cologne","stuttgart","dresden","stockholm","oslo","copenhagen",
 "helsinki","reykjavik","tokyo","kyoto","osaka","hiroshima","nagasaki","beijing","shanghai",
 "hong kong","macau","seoul","taipei","bangkok","saigon","hanoi","manila","jakarta","singapore",
 "kuala lumpur","mumbai","bombay","delhi","new delhi","calcutta","kolkata","madras","chennai",
 "bangalore","karachi","lahore","kabul","tehran","baghdad","basra","damascus","beirut","amman",
 "jerusalem","tel aviv","cairo","alexandria","casablanca","marrakech","tunis","algiers","tripoli",
 "nairobi","lagos","accra","johannesburg","cape town","durban","addis ababa","khartoum",
 "sydney","melbourne","brisbane","perth","adelaide","auckland","wellington","toronto","montreal",
 "vancouver","ottawa","calgary","edmonton","quebec","winnipeg","halifax","mexico city","tijuana",
 "guadalajara","acapulco","havana","kingston","nassau","san juan","panama city","bogota","lima",
 "quito","caracas","santiago","buenos aires","rio de janeiro","sao paulo","brasilia","montevideo",
 "la paz","asuncion","nice","cannes","marseille","lyon","bordeaux","monte carlo","seville",
 "valencia","porto","bruges","antwerp","rotterdam","the hague","salzburg","innsbruck","bern"}

REGIONS = {"europe","asia","africa","north america","south america","central america","oceania",
 "antarctica","the arctic","arctic","antarctic","the caribbean","caribbean","scandinavia",
 "the middle east","middle east","eastern europe","western europe","southeast asia","the balkans",
 "new england","the midwest","midwest","the south","the west","the east","the northwest",
 "the southwest","southern california","northern california","the east coast","the west coast",
 "appalachia","the great plains","siberia","patagonia","bavaria","tuscany","sicily","sardinia",
 "corsica","catalonia","andalusia","provence","normandy","brittany","flanders","wallonia",
 "bohemia","moravia","transylvania","crimea","the sahara","sahara","the gobi","the outback",
 "the himalayas","the alps","alps","the andes","the rockies","the pyrenees","the balkans",
 "the pacific","pacific","the atlantic","atlantic","the mediterranean","mediterranean",
 "the pacific ocean","the atlantic ocean","the indian ocean","the baltic","the adriatic",
 "the north pole","the south pole","scandinavia","polynesia","micronesia","melanesia"}

LANDMARKS = {"central park","times square","broadway","harlem","brooklyn","manhattan","the bronx",
 "bronx","queens","staten island","greenwich village","wall street","fifth avenue","hollywood",
 "sunset boulevard","the white house","the pentagon","the statue of liberty","the empire state building",
 "the golden gate bridge","the brooklyn bridge","madison square garden","yankee stadium",
 "grand central station","ellis island","alcatraz","the grand canyon","yellowstone","yosemite",
 "mount rushmore","niagara falls","the mississippi river","the hudson river","the east river",
 "the rio grande","the colorado river","the nile","the amazon","the thames","the seine","the danube",
 "the rhine","the eiffel tower","notre dame","the louvre","the vatican","vatican","the colosseum",
 "the acropolis","buckingham palace","westminster","the tower of london","big ben","the kremlin",
 "red square","the great wall","the taj mahal","pearl harbor","the alamo","alamo","west point",
 "arlington","the panama canal","the suez canal","sesame street","long island","cape cod",
 "martha's vineyard","catalina","key west","the everglades","death valley","the mojave",
 "lake michigan","lake tahoe","crystal lake","loch ness","mount everest","mount fuji","kilimanjaro"}

FICTIONAL = {"gotham","gotham city","metropolis","krypton","smallville","arkham","arkham asylum",
 "narnia","middle-earth","mordor","the shire","hogwarts","wonderland","oz","the emerald city",
 "neverland","atlantis","camelot","asgard","wakanda","pandora","tatooine","vulcan","skynet",
 "springfield","bedrock","duckburg","mayberry","twin peaks","sunnydale","haddonfield","amity",
 "crystal lake","silent hill","raccoon city","shangri-la","el dorado","xanadu","utopia","eden",
 "hell","heaven","purgatory","valhalla","olympus","mount olympus","the great valley","bluesville",
 "zion","the matrix","flatland","matool","bashan","eastland","thornfield","panisse","casbah",
 "sesame street","the daily planet","the north pole","transylvania"}

NOT_PLACE = {"stooges","sheriff","detective","magician","monster","psycho","king","queen","satan",
 "santa","santa claus","superman","king kong","pinocchio","thumbelina","hercules","rapunzel",
 "pikachu","chucky","shaggy","velma","big bird","elmer fudd","porky","taz","gossamer","piggy",
 "bimbo","bingo","nacho","gypsy","rebels","bears","amigos","states","valley","lake","river",
 "sun","centre","horn","swan","pearl","crystal","zero","fountain","darkness","paradise","titan",
 "jupiter","mars","earth","mercury","venus","saturn","neptune","pluto","moon","ai","rv","b.o.",
 "d.a.","g.i.","bb","e.b.","t.c.","t.r.","c.c.","j.d.","uther","zurg","darkrai","magneto",
 "skynet","triton","matoran","kahuna","bullseye","petunia","scowl","guile","mustang","winnebago",
 "dodge","abbey","salem","troy","sparta","jericho","babylon","pompeii","carthage"}

# ------------------------------------------------------------- canonical forms
CANON = {
 "u.s.":"United States","us":"United States","usa":"United States","america":"United States",
 "the united states":"United States","the united states of america":"United States",
 "united states of america":"United States","the u.s.":"United States","the us":"United States",
 "l.a.":"Los Angeles","la":"Los Angeles","nyc":"New York City","d.c.":"Washington, D.C.",
 "washington dc":"Washington, D.C.","washington d.c.":"Washington, D.C.",
 "uk":"United Kingdom","the united kingdom":"United Kingdom","great britain":"United Kingdom",
 "britain":"United Kingdom","england":"England","ussr":"Soviet Union",
 "the soviet union":"Soviet Union","bombay":"Mumbai","calcutta":"Kolkata","madras":"Chennai",
 "saigon":"Ho Chi Minh City","vegas":"Las Vegas","frisco":"San Francisco",
 "the bronx":"Bronx","the caribbean":"Caribbean","the middle east":"Middle East",
 "the pacific":"Pacific","the atlantic":"Atlantic","the mediterranean":"Mediterranean",
 "the arctic":"Arctic","the sahara":"Sahara","the alps":"Alps","the midwest":"Midwest",
}

PLACES = COUNTRIES | US_STATES | CITIES | REGIONS | LANDMARKS

def norm(s):
    s = s.strip()
    s = re.sub(r"['’]s$", "", s)             # possessive: "New York's" -> "New York"
    s = unicodedata.normalize("NFKD", s)
    return s

def key(s):
    k = norm(s).lower()
    k = re.sub(r"^the\s+", "", k) if k not in PLACES and k not in FICTIONAL else k
    return k

def verdict_for(surface, label):
    base = norm(surface)
    k = base.lower()
    k2 = re.sub(r"^the\s+", "", k)
    for cand in (k, k2):
        if cand in FICTIONAL:  return "fictional", CANON.get(cand, base)
        if cand in NOT_PLACE:  return "other", ""
        if cand in PLACES:     return "place", CANON.get(cand, base.title() if base.islower() else base)
        if cand in CANON:      return "place", CANON[cand]
    return "", ""

rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig", newline="")))
out = Counter(); filled = 0; cov_filled = 0; total_m = sum(int(r["n_mentions"]) for r in rows)
for r in rows:
    v, c = verdict_for(r["surface"], r["label"])
    if v:
        r["verdict"] = v
        if c and c.lower() != norm(r["surface"]).lower():
            r["canonical"] = c
        filled += 1; cov_filled += int(r["n_mentions"])
    out[v or "(left blank)"] += 1

bak = SRC.with_suffix(".csv.bak")
if not bak.exists():
    bak.write_bytes(SRC.read_bytes())
with SRC.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print(f"rows: {len(rows):,}")
print(f"auto-filled: {filled:,} ({100*filled/len(rows):.1f}% of types)")
print(f"mention coverage decided: {cov_filled:,}/{total_m:,} ({100*cov_filled/total_m:.1f}%)")
for k, v in out.most_common(): print(f"   {k:14s} {v:,}")
print(f"\nbackup: {bak}")
