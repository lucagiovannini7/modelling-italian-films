# -*- coding: utf-8 -*-
"""Fourth pass: recover real but less-famous places that defaulted to 'person'."""
import csv, re, sys
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import GAZ_REVIEW
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else GAZ_REVIEW

# High-precision toponym suffixes. Deliberately excludes -ford/-field/-ton/-land,
# which are at least as common in surnames as in place names.
PLACE_SUFFIX = re.compile(r"""(ville|burgh|burg|borough|shire|stan|grad|polis|chester|cester|
    mouth|haven|bury|dorf|hausen|heim|wick|thorpe|holm|fjord|sund|vik)$""", re.X | re.I)

PLACE_PREFIX = re.compile(r"^(puerto|punta|playa|sierra|costa|isla|bahia|val|vale|glen|loch|"
                          r"ben|kill|nova|alta|baja|gran|campo|villa|ciudad|wadi|jebel)\s", re.I)

EXTRA_PLACES = {
 # regions, territories, historical states
 "herzegovina","chechnya","yukon","nunavut","labrador","newfoundland","saskatchewan","manitoba",
 "alberta","ontario","quebec","british columbia","galicia","andalucia","aragon","navarre",
 "piedmont","lombardy","liguria","veneto","umbria","calabria","apulia","puglia","basilicata",
 "abruzzo","molise","campania","lazio","marche","emilia-romagna","friuli","trentino","valle d'aosta",
 "silesia","pomerania","masuria","wallachia","moldavia","dalmatia","istria","slavonia","banat",
 "thrace","macedonia","epirus","thessaly","peloponnese","anatolia","cappadocia","galilee","judea",
 "samaria","sinai","nubia","punjab","bengal","gujarat","kerala","rajasthan","assam","kashmir",
 "manchuria","yunnan","sichuan","hokkaido","kyushu","honshu","okinawa","bavaria","saxony",
 "westphalia","rhineland","swabia","thuringia","hesse","brandenburg","schleswig","holstein",
 # ancient and classical cities
 "thebes","nineveh","ur","tyre","sidon","ephesus","corinth","delphi","mycenae","knossos",
 "alexandria","antioch","constantinople","byzantium","samarkand","petra","palmyra","persepolis",
 # further cities
 "heidelberg","passaic","hoboken","yonkers","scranton","allentown","bethlehem","camden","paterson",
 "poughkeepsie","schenectady","syracuse","utica","binghamton","elmira","ithaca","saratoga",
 "bangor","portsmouth","concord","burlington","montpelier","worcester","springfield","lowell",
 "new haven","bridgeport","stamford","greenwich","danbury","waterbury","norwalk","westport",
 "annapolis","frederick","hagerstown","wilmington","dover","lancaster","harrisburg","erie",
 "toledo","akron","dayton","youngstown","canton","lima","flint","lansing","kalamazoo","saginaw",
 "grand rapids","ann arbor","dearborn","pontiac","gary","peoria","rockford","champaign","evanston",
 "aurora","joliet","decatur","bloomington","terre haute","fort wayne","evansville","muncie",
 "green bay","madison","racine","kenosha","oshkosh","duluth","rochester","st. paul","saint paul",
 "topeka","lawrence","manhattan kansas","hutchinson","salina","dodge","abilene","waco","tyler",
 "odessa","midland","beaumont","galveston","brownsville","mcallen","corpus christi","lubbock",
 "boulder","aspen","durango","pueblo","colorado springs","laramie","casper","billings","missoula",
 "bozeman","spokane","tacoma","olympia","bellingham","eugene","salem oregon","medford","bend",
 "boise","pocatello","ogden","provo","moab","flagstaff","sedona","yuma","mesa","scottsdale",
 "bakersfield","modesto","stockton","salinas","monterey","santa cruz","eureka","redding","chico",
 "cologne","munich","leipzig","nuremberg","bonn","essen","dortmund","bremen","hannover","mainz",
 "lyon","toulouse","nantes","strasbourg","lille","rennes","grenoble","dijon","reims","avignon",
 "bilbao","zaragoza","malaga","granada","cordoba","toledo spain","salamanca","santander","vigo",
 "naples","bari","catania","verona","padua","trieste","parma","modena","perugia","siena","pisa",
 "rimini","ravenna","cagliari","messina","taranto","salerno","brescia","bergamo","como",
 "graz","linz","salzburg","basel","lausanne","lucerne","lugano","ghent","liege","bruges","utrecht",
 "eindhoven","groningen","maastricht","aarhus","odense","bergen","trondheim","gothenburg","malmo",
 "turku","tampere","tallinn","riga","vilnius","minsk","lviv","odessa ukraine","kharkiv","donetsk",
 "sevastopol","yalta","sochi","volgograd","novosibirsk","vladivostok","irkutsk","omsk","kazan",
 "monaco","andorra","liechtenstein","san marino","gibraltar","malta","cyprus","crete","rhodes",
 "corfu","mykonos","santorini","ibiza","mallorca","majorca","minorca","tenerife","madeira","azores",
}

GROUPS = {"philistines","romans","greeks","spartans","vikings","nazis","confederates","yankees",
          "rebels","bioroids","matoran","klingons","daleks","borg","jedi","sith","munchkins"}

rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig", newline="")))
ch = Counter()
for r in rows:
    s = re.sub(r"['’]s$", "", r["surface"].strip())
    low = s.lower(); bare = re.sub(r"^the\s+", "", low)
    old = r["verdict"]
    if r["verdict"] == "person":
        if bare in EXTRA_PLACES or low in EXTRA_PLACES:
            r["verdict"] = "place"
        elif PLACE_SUFFIX.search(bare.split()[-1]) and bare not in {"thorpe"}:
            r["verdict"] = "place"
        elif PLACE_PREFIX.match(bare):
            r["verdict"] = "place"
        elif bare.endswith(" keys") or bare.endswith(" county") or bare.endswith(" island"):
            r["verdict"] = "place"
    if bare in GROUPS:
        r["verdict"] = "other"
    if r["verdict"] != old: ch[f"{old} -> {r['verdict']}"] += 1

with SRC.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("changes:", dict(ch))
tot = sum(int(r["n_mentions"]) for r in rows); mv = Counter()
for r in rows: mv[r["verdict"]] += int(r["n_mentions"])
print("mentions:", {k: f"{v:,} ({100*v/tot:.1f}%)" for k, v in mv.most_common()})
print("types   :", dict(Counter(r["verdict"] for r in rows).most_common()))
print("all filled:", all(r["verdict"].strip() for r in rows))
