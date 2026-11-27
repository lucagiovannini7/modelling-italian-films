# -*- coding: utf-8 -*-
"""Second pass: resolve everything the place lists left blank.

Rules, in order of confidence:
  1. place-shaped multiword names (Lake X, San X, X City, Fort X, ...)  -> place
  2. known given names / common surnames                                -> person
  3. label-based default for the remainder, stated explicitly below
"""
import csv, re, sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import GAZ_REVIEW
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else GAZ_REVIEW

GIVEN = set("""
aaron abbie abby abel abigail ada adam addie adele adrian agnes aidan aiden aimee alan albert
alberto alex alexa alexander alexandra alexis alfred alice alicia alison allan allen allison
alma alonzo alvin amanda amber amelia amy ana anders andre andrea andrew andy angel angela
angelica angelina angie anita ann anna annabel annabelle anne annette annie anthony antoine
antonio april archie arlene armand arnold arthur ashley audrey august augustus austin ava avery
barbara barney barry bart basil beatrice beau becca becky belinda bella belle ben benjamin
bennie benny bernard bernice bert bertha beryl bess bessie beth bethany betsy bette bettie betty
beverly bianca bill billie billy blake blanche bob bobbie bobby bonnie boris brad bradley brady
brandon brandy brenda brendan brent brett brian briana bridget britney brittany brock brooke
bruce bruno bryan bryce buck bud buddy burt byron caleb calvin cameron camille candace candy
cara carl carla carlos carmen carol carole caroline carolyn carrie carter casey cassandra
cassie catherine cathy cecil cecilia cedric celeste celia chad chance chandler chantal charlene
charles charley charlie charlotte chase chelsea cheryl chester chloe chris christian christina
christine christopher chuck cindy claire clara clare clarence clark claude claudia clay clayton
clement cliff clifford clint clinton clyde cody colby cole colin colleen conner connie connor
conrad constance cora cordelia corey corinne cornelius cory courtney craig crystal curtis curly
cynthia cyrus daisy dale dallas dalton damian damon dan dana dane daniel danielle danny daphne
dara darcy daria darla darlene darrell darren darryl dave david davis dawn dean deanna debbie
deborah debra declan dee delia delilah della delmar denise dennis derek derrick desiree desmond
destiny devin devon dexter diana diane dick diego dina dinah dixie dolly dolores dominic don
donald donna donnie dora doreen dorian doris dorothy doug douglas drew duane dudley duncan
dustin dwayne dwight dylan earl eddie edgar edith edmund edna eduardo edward edwin edwina
eileen elaine eleanor elena eli elias elijah elinor elise eliza elizabeth ella ellen elliot
ellis elmer eloise elsa elsie elton elvira emil emilia emily emma emmett enid eric erica erik
erin ernest ernie errol esther ethan ethel etta eugene eunice eva evan evelyn everett faith
fay faye felicia felicity felix fern fernando fiona flora florence floyd forrest frances
francesca francine francis francisco frank frankie franklin fred freddie frederick freya gabe
gabriel gabriella gail gareth garrett gary gavin gene geoff geoffrey george georgia georgina
gerald geraldine gerda gerry gertrude gilbert gina ginger giovanni gladys glen glenda glenn
gloria gordon grace gracie grady graham grant greg gregory greta gretchen griffin guy gwen
gwendolyn hal haley hank hannah harold harriet harry harvey hattie hazel heather hector heidi
helen helena henry herb herbert herman hilda hollis holly homer hope horace howard hubert hugh
hugo hunter ian ida ignatius imogen ina ines ingrid irene iris irma irving isaac isabel isabella
isaiah israel ivan ivy izzy jack jackie jackson jacob jacqueline jade jaime jake james jamie
jan jane janet janice jared jasmine jason jasper javier jay jayne jean jeanette jeanne jeff
jefferson jeffrey jenna jennifer jenny jeremiah jeremy jerome jerry jess jesse jessica jessie
jesus jill jim jimmy jo joan joanna joanne jocelyn jodie jody joe joel joey johanna john johnny
jolene jon jonah jonas jonathan joni jordan jorge jose joseph josephine josh joshua josie joy
joyce juan juanita judd jude judith judy jules julia julian julie juliet june justin justine
kaitlin kara karen karin karl kate katherine kathleen kathryn kathy katie katrina kay kayla
keith kelly kelsey ken kendall kenneth kenny kent kerry kevin kim kimberly kirk kirsten kit
kitty klara kris krista kristen kristin kurt kyle lacey lamar lana lance larry latoya laura
laurel lauren laurence laurie lawrence lea leah lee leigh leland lena lenny leo leon leona
leonard leonora leroy leslie lester letty lewis liam libby lila lillian lily linda lindsay
lionel lisa lloyd logan lois lola lonnie lora loretta lorena lori lorna lorraine lou louie
louis louisa louise lucas lucille lucinda lucy luis luke lula luther lydia lyle lynn mabel
mac mack madeline madge madison mae maggie magnus maisie mallory mamie mandy manuel marc
marcel marcia marco marcus margaret margo margot maria marian marianne marie marilyn marina
mario marion marisa marjorie mark marla marlene marsha marshall marta martha martin marty
marvin mary maryann mason matilda matt matthew maude maureen maurice max maxine maya maynard
megan meg mel melanie melinda melissa melvin mercedes meredith merle mia micah michael michele
michelle mickey miguel mike mildred miles millie milo milton mindy miranda miriam misty mitch
mitchell moira molly mona monica monty morgan morris moses muriel murray myra myrna myron
nadia nadine nancy naomi natalie nate nathan nathaniel neal ned neil nell nellie nelson nick
nicky nicola nicolas nicole nigel nikki nina noah noel nora norah noreen norma norman octavia
odette olga olive oliver olivia ollie opal ophelia orson orville oscar otis otto owen pablo
paco paddy paige pam pamela pat patricia patrick patsy patti patty paul paula paulina pearl
pedro peg peggy penelope penny percy perry pete peter petra phil philip phillip phoebe phyllis
pierre polly preston priscilla quentin quinn rachel rae ralph ramon ramona randall randy raoul
raphael raquel raul ray raymond rebecca rebekah reed regan reggie regina reginald rene renee
reuben rex rhea rhoda rhonda rich richard rick ricky rita rob robbie robert roberta robin
robyn rocco rochelle rocky rod roderick rodney roger roland rolf ron ronald ronnie rory rosa
rosalie rosalind rose rosemary rosie ross roxanne roy ruben ruby rudy rufus russ russell ruth
ryan sabrina sadie sally salvatore sam samantha samara samuel sandra sandy sara sarah sasha
saul scott sean sebastian selena selina serena seth seymour shane shannon shari sharon shaun
shawn sheila shelby sheldon shelley sherry sheryl shirley sid sidney silas simon sofia solomon
sondra sonia sonja sonya sophia sophie spencer stacey stacy stan stanley stella stephanie
stephen sterling steve steven stewart stuart sue susan susanna susie suzanne suzy sybil sylvia
tabitha tad talia tamara tammy tania tanya tara ted teddy terence teresa teri terri terry tess
tessa thelma theo theodore theresa thomas tiffany tilda tillie tim timothy tina toby todd tom
tommy toni tony tonya tracy travis trent trevor tricia trina trish tristan troy trudy tucker
ty tyler tyrone ursula valerie van vanessa vera verna vernon veronica vicky victor victoria
vince vincent viola violet virgil virginia vivian wade wallace walt walter wanda ward warren
wayne wendell wendy wesley whitney wilbur wiley wilfred will willa willard william willie
willow wilma winston woody wyatt yolanda yvette yvonne zach zachary zack zelda zoe
""".split())

SURNAME_HINT = re.compile(r"""^(mc|mac|o')|
    (son|sen|berg|stein|man|mann|ski|sky|ovich|enko|ez|es|ini|elli|otti|ucci|ano|ieri|
     ford|wood|field|well|worth|ton|ham|burn|shaw|stone|house|smith|wright|baker|cooper|
     hall|king|lord|knight|bell|brooks|rivers|banks|marsh|crowe|wolfe|fox|hunt)$""",
    re.X | re.I)

PLACE_PATTERN = re.compile(r"""
    ^(lake|mount|mt\.?|fort|ft\.?|port|cape|san|santa|sao|st\.?|saint|new|old|north|south|east|
      west|upper|lower|little|big|great|el|los|las|la|le|rio|monte|val|castel)\s
  | \s(city|county|island|islands|valley|river|beach|springs|falls|harbor|harbour|bay|
      heights|hills|park|village|town|township|creek|lake|mountain|mountains|desert|canyon|
      peninsula|province|district|republic|kingdom|states|territory|coast|plains|basin|
      street|avenue|boulevard|square|bridge|tower|station|airport|hotel|university|college|
      hospital|prison|stadium|cathedral|church|castle|palace|museum|theatre|theater)$
""", re.X | re.I)

rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig", newline="")))
stats = Counter(); rule = Counter()

for r in rows:
    if r["verdict"].strip():
        stats[r["verdict"].strip()] += 1
        continue
    s = re.sub(r"['’]s$", "", r["surface"].strip())
    low = s.lower()
    words = low.split()
    v = None; why = ""

    if PLACE_PATTERN.search(low):
        v, why = "place", "place-pattern"
    elif len(words) == 1 and low in GIVEN:
        v, why = "person", "given-name"
    elif len(words) == 2 and words[0] in GIVEN:
        v, why = "person", "given+surname"
    elif len(words) == 1 and SURNAME_HINT.search(low):
        v, why = "person", "surname-shape"
    elif r["label"] == "FAC":
        v, why = "place", "default:FAC"
    else:
        v, why = "person", "default:unrecognised"

    r["verdict"] = v
    stats[v] += 1; rule[why] += 1

with SRC.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

total_m = sum(int(r["n_mentions"]) for r in rows)
print(f"rows: {len(rows):,}   all verdicts filled: {all(r['verdict'].strip() for r in rows)}")
print("\nverdict distribution (types):")
for k, v in stats.most_common(): print(f"   {k:10s} {v:,}")
print("\nverdict distribution (mentions):")
mv = Counter()
for r in rows: mv[r["verdict"]] += int(r["n_mentions"])
for k, v in mv.most_common(): print(f"   {k:10s} {v:,}  ({100*v/total_m:.1f}%)")
print("\nrule used for the previously-blank rows:")
for k, v in rule.most_common(): print(f"   {k:22s} {v:,}")
