"""Search strategy: games, topic terms, and query templates.

Everything that determines *what was searched for* lives here so the search
strategy can be reported verbatim in a methods section (see docs/SEARCH_STRATEGY.md,
which is generated from this file by scripts/06_document.py).
"""
from __future__ import annotations

# key, display name, search aliases (first = primary query string), category,
# cultures / traditions depicted, topic words used in queries
GAMES = [
    # ---- myth-based (focus of the companion study) ----
    ("god_of_war", "God of War", ["god of war"], "myth", ["Norse", "Greek"], ["norse mythology", "greek mythology"]),
    ("ac_odyssey", "Assassin's Creed Odyssey", ["assassin's creed odyssey", "ac odyssey"], "myth+history", ["Greek"], ["greek mythology", "ancient greece"]),
    ("ac_origins", "Assassin's Creed Origins", ["assassin's creed origins", "ac origins"], "myth+history", ["Egyptian"], ["egyptian mythology", "ancient egypt"]),
    ("ac_valhalla", "Assassin's Creed Valhalla", ["assassin's creed valhalla", "ac valhalla"], "myth+history", ["Norse"], ["norse mythology", "vikings"]),
    ("black_myth_wukong", "Black Myth: Wukong", ["black myth wukong", "wukong"], "myth", ["Chinese"], ["journey to the west", "chinese mythology"]),
    ("okami", "Okami", ["okami"], "myth", ["Japanese"], ["japanese mythology", "shinto"]),
    ("hades", "Hades", ["hades game", "hades supergiant"], "myth", ["Greek"], ["greek mythology"]),
    ("age_of_mythology", "Age of Mythology", ["age of mythology"], "myth", ["Greek", "Norse", "Egyptian"], ["mythology"]),
    ("immortals_fenyx", "Immortals Fenyx Rising", ["immortals fenyx rising"], "myth", ["Greek"], ["greek mythology"]),
    ("smite", "Smite", ["smite"], "myth", ["Multiple"], ["mythology", "gods"]),
    ("hellblade", "Hellblade: Senua's Sacrifice", ["hellblade"], "myth", ["Norse", "Celtic"], ["norse mythology", "celtic"]),
    ("persona_smt", "Persona / Shin Megami Tensei", ["persona", "shin megami tensei"], "myth", ["Multiple"], ["mythology", "demons mythology"]),
    ("ghost_of_tsushima", "Ghost of Tsushima", ["ghost of tsushima"], "history", ["Japanese"], ["japanese history", "samurai history"]),
    ("fate_grand_order", "Fate/Grand Order", ["fate grand order", "fgo"], "myth+history", ["Multiple"], ["mythology", "history"]),
    ("genshin", "Genshin Impact", ["genshin impact"], "myth", ["Multiple"], ["mythology", "culture"]),
    ("never_alone", "Never Alone (Kisima Ingitchuna)", ["never alone game"], "myth", ["Inupiaq"], ["inupiat culture", "indigenous"]),
    ("titan_quest", "Titan Quest", ["titan quest"], "myth", ["Greek", "Egyptian", "Chinese"], ["mythology"]),
    ("jotun_valheim", "Jotun / Valheim", ["valheim", "jotun game"], "myth", ["Norse"], ["norse mythology"]),
    ("raji", "Raji: An Ancient Epic", ["raji an ancient epic"], "myth", ["Hindu"], ["hindu mythology", "indian mythology"]),
    ("nioh_sekiro", "Nioh / Sekiro", ["nioh", "sekiro"], "myth+history", ["Japanese"], ["japanese history", "yokai"]),
    ("dynasty_warriors", "Dynasty Warriors / Three Kingdoms", ["dynasty warriors", "total war three kingdoms"], "history", ["Chinese"], ["three kingdoms history", "chinese history"]),
    ("witcher", "The Witcher", ["witcher 3", "the witcher"], "myth", ["Slavic"], ["slavic mythology", "slavic folklore"]),
    ("zelda_elden", "Elden Ring / Skyrim (myth-inspired)", ["skyrim", "elden ring"], "myth-inspired", ["Norse", "Celtic"], ["norse mythology", "mythology"]),
    ("stray_gods_apotheon", "Stray Gods / Apotheon", ["stray gods", "apotheon"], "myth", ["Greek"], ["greek mythology"]),
    ("total_war_troy", "Total War Saga: Troy", ["total war troy"], "myth+history", ["Greek"], ["iliad", "trojan war"]),
    # ---- history-based ----
    ("assassins_creed", "Assassin's Creed (series)", ["assassin's creed", "assassins creed"], "history", ["Multiple"], ["history"]),
    ("ac_ezio", "Assassin's Creed II / Ezio trilogy", ["assassin's creed 2", "ezio"], "history", ["Italian Renaissance"], ["renaissance", "italian history"]),
    ("ac_unity_3", "Assassin's Creed III / Unity", ["assassin's creed unity", "assassin's creed 3"], "history", ["French Revolution", "American Revolution"], ["french revolution", "american revolution"]),
    ("ac_discovery_tour", "Assassin's Creed Discovery Tour", ["discovery tour"], "history", ["Greek", "Egyptian", "Norse"], ["history", "classroom"]),
    ("civilization", "Sid Meier's Civilization", ["civilization game", "civ 5", "civ 6"], "history", ["Multiple"], ["history", "world history"]),
    ("age_of_empires", "Age of Empires", ["age of empires"], "history", ["Multiple"], ["history", "medieval history"]),
    ("crusader_kings", "Crusader Kings", ["crusader kings"], "history", ["Medieval"], ["medieval history", "history"]),
    ("europa_universalis", "Europa Universalis", ["europa universalis", "eu4"], "history", ["Early modern"], ["history", "geography"]),
    ("hearts_of_iron", "Hearts of Iron", ["hearts of iron", "hoi4"], "history", ["WWII"], ["ww2 history", "history"]),
    ("victoria", "Victoria (Paradox)", ["victoria 3", "victoria 2"], "history", ["19th century"], ["history"]),
    ("total_war", "Total War (series)", ["total war", "rome total war"], "history", ["Multiple"], ["history", "roman history"]),
    ("kingdom_come", "Kingdom Come: Deliverance", ["kingdom come deliverance"], "history", ["Medieval Bohemia"], ["medieval history", "czech history"]),
    ("pentiment", "Pentiment", ["pentiment"], "history", ["Early modern Germany"], ["history", "reformation"]),
    ("red_dead", "Red Dead Redemption", ["red dead redemption"], "history", ["American West"], ["american history", "history"]),
    ("oregon_trail", "The Oregon Trail", ["oregon trail game"], "history", ["American West"], ["history"]),
    ("valiant_hearts", "Valiant Hearts / Battlefield 1", ["valiant hearts", "battlefield 1"], "history", ["WWI"], ["ww1 history", "world war 1"]),
    ("call_of_duty_ww2", "Call of Duty / Medal of Honor (WWII)", ["call of duty ww2", "medal of honor"], "history", ["WWII"], ["ww2 history"]),
    ("ghost_recon_1979", "1979 Revolution / This War of Mine", ["1979 revolution black friday", "this war of mine"], "history", ["Iran", "Bosnia"], ["history"]),
    ("la_noire_mafia", "L.A. Noire / Mafia", ["la noire", "mafia definitive edition"], "history", ["20th-century US"], ["history"]),
    ("rise_of_ronin", "Rise of the Ronin / Like a Dragon: Ishin", ["rise of the ronin", "like a dragon ishin"], "history", ["Bakumatsu Japan"], ["japanese history", "bakumatsu"]),
    ("ryse_shadow", "Ryse / Imperator / Rome games", ["ryse son of rome", "imperator rome"], "history", ["Roman"], ["roman history"]),
    ("anno_pharaoh", "Pharaoh / Caesar / Anno city-builders", ["pharaoh game", "caesar 3", "anno 1800"], "history", ["Egyptian", "Roman"], ["history", "ancient egypt"]),
    ("carmen_sandiego", "Carmen Sandiego / edutainment", ["carmen sandiego"], "history", ["Multiple"], ["geography", "history"]),
    ("sabaton_wot", "World of Tanks / War Thunder", ["war thunder", "world of tanks"], "history", ["WWII"], ["history", "tank history"]),
    ("mount_blade", "Mount & Blade / Manor Lords", ["mount and blade", "manor lords"], "history", ["Medieval"], ["medieval history"]),
]

# ---------------------------------------------------------------- Reddit posts
# crawl4ai /reddit/search requires all (non-stop) words, so each template is a
# small bag of words. {g} = quoted game alias, {t} = topic term.
REDDIT_POST_TEMPLATES = [
    '"{g}" taught me {t}',
    '"{g}" got me into {t}',
    '"{g}" made me interested in {t}',
    '"{g}" learned {t}',
    '"{g}" sparked interest {t}',
    '"{g}" history class',
    '"{g}" educational learned real history',
]

GENERIC_REDDIT_POST_QUERIES = [
    "video games taught me history",
    "video game taught you history",
    "games that taught you history",
    "what game taught you the most history",
    "learned more history from video games than school",
    "games got you into history",
    "game got me into mythology",
    "games that got you into mythology",
    "video games taught me mythology",
    "learned mythology from video games",
    "game sparked interest in history",
    "game sparked my interest in mythology",
    "video game made me want to study history",
    "history major because of video game",
    "history degree because of video games",
    "video game helped me in history class",
    "passed history exam thanks to video game",
    "history teacher used video game in class",
    "games made you research real history",
    "wikipedia rabbit hole after playing game history",
    "learned about a culture from a video game",
    "video game made me appreciate culture",
    "video game inspired me to visit museum",
    "video game inspired travel historical site",
    "games taught me geography",
    "video games taught me geography history",
    "games that teach mythology",
    "educational value of historical video games",
    "games gave me wrong idea about history",
    "historical inaccuracy game misconception learned",
    "what did you learn from video games",
    "what game taught you something real",
    "game made me read the book mythology",
    "read journey to the west because of game",
    "read the iliad because of game",
    "read the edda because of god of war",
    "started learning japanese history because of game",
    "game got me interested in ancient greece",
    "game got me interested in ancient egypt",
    "game got me interested in vikings norse",
    "game got me into chinese mythology",
    "paradox games taught me history geography",
    "video games historical knowledge surprised teacher",
    "knew the answer in class because of video game",
    "video games learn history adult",
    "kids learning history from video games",
    "my son learned history from video game",
    "mythology knowledge comes from video games",
]

# Subreddit-scoped searches (query, subreddit)
SUBREDDIT_QUERIES = [
    ("video games taught", "history"), ("video game got me into history", "history"),
    ("video games", "AskHistorians"), ("learned from video game", "AskHistorians"),
    ("video game", "mythology"), ("game got me into", "mythology"),
    ("god of war", "norsemythology"), ("video game", "norsemythology"), ("video game", "GreekMythology"),
    ("hades got me into", "GreekMythology"), ("game", "ChineseMythology"), ("wukong", "ChineseMythology"),
    ("taught me history", "gaming"), ("learned history", "gaming"), ("mythology learned", "gaming"),
    ("history learned", "patientgamers"), ("taught me", "truegaming"), ("learn history", "truegaming"),
    ("game taught you history", "AskReddit"), ("video game taught you", "AskReddit"),
    ("learned from video games", "AskReddit"), ("video game history class", "AskReddit"),
    ("video games", "historyteachers"), ("assassin's creed", "historyteachers"), ("video game", "Teachers"),
    ("taught me history", "paradoxplaza"), ("learned history", "civ"), ("taught me history", "totalwar"),
    ("learned history", "assassinscreed"), ("got me into history", "assassinscreed"), ("discovery tour", "assassinscreed"),
    ("norse mythology learned", "GodofWar"), ("got me into mythology", "GodofWar"),
    ("journey to the west", "BlackMythWukong"), ("chinese culture learned", "BlackMythWukong"),
    ("mythology", "HadesTheGame"), ("got me into greek mythology", "HadesTheGame"),
    ("history", "ghostoftsushima"), ("japanese mythology", "Okami"), ("history learned", "kingdomcome"),
    ("history", "CrusaderKings"), ("learned history", "eu4"), ("history learned", "aoe2"),
    ("video games", "AskAnthropology"), ("video games", "ancientrome"), ("video game", "ancientegypt"),
    ("video game", "ancientgreece"), ("video games", "MedievalHistory"), ("video game", "classics"),
]

# -------------------------------------------------------------- Reddit comments
# scrapecreators /reddit/search filter=comments. {g} = unquoted primary alias.
REDDIT_COMMENT_TEMPLATES = [
    '"{g}" "taught me" history',
    '"{g}" "got me into" {t}',
    '"{g}" "learned more" {t}',
]
GENERIC_REDDIT_COMMENT_QUERIES = [
    '"video games" "taught me" history',
    '"games" "got me into" mythology',
    '"game" "got me into" history',
    '"because of" "video game" "history major"',
    '"video game" "history class" "already knew"',
    '"learned more" history "from video games" school',
    '"wikipedia" "rabbit hole" game mythology',
    '"game" "made me" read mythology',
    '"game" "sparked my interest" history',
    '"game" "sparked my interest" mythology',
    '"video games" "history teacher"',
    '"games" "interest in history" started',
    '"game" "made me want to visit" history',
    '"game" "made me appreciate" culture',
    '"game" "looked up" "real history"',
]

# --------------------------------------------------------------------- YouTube
YOUTUBE_TEMPLATES = [
    "{g} mythology explained",
    "historian reacts {g}",
    "real history behind {g}",
    "{g} historical accuracy",
]
GENERIC_YOUTUBE_QUERIES = [
    "video games that teach history", "what video games taught me about history",
    "video games that teach mythology", "can video games teach history",
    "learning history through video games", "games that got me into mythology",
    "historian reacts video games", "classicist reacts video game greek mythology",
    "egyptologist reacts assassin's creed origins", "mythology in video games explained",
    "how video games got me into history", "history teacher reacts video games",
    "norse mythology expert reacts god of war", "journey to the west explained black myth wukong",
    "japanese mythology in okami explained", "assassin's creed discovery tour classroom",
    "video games made me love history", "historical video games educational value",
    "archaeologist reacts video games", "chinese mythology expert reacts black myth wukong",
]

# ---------------------------------------------------------------------- TikTok
TIKTOK_TEMPLATES = [
    "{g} taught me {t}",
    "{g} got me into {t}",
]
GENERIC_TIKTOK_QUERIES = [
    "video games taught me history", "games that taught me mythology", "video games got me into history",
    "learned history from video games", "learned mythology from video games", "history class video games knew the answer",
    "history major because of video games", "games that teach you history", "historian reacts video game",
    "video game got me into greek mythology", "video game got me into norse mythology", "gamers in history class",
    "when the history teacher mentions assassins creed", "things video games taught me", "mythology nerd because of video games",
    "history teacher video games classroom", "learning about culture through video games", "games that made me love history",
    "paradox games history knowledge", "civilization game taught me",
]

# --------------------------------------------------------------------------- X
# One compound boolean query per alias (<= 512 chars). {g} = quoted alias.
X_TEMPLATE = (
    '"{g}" ("taught me" OR "learned" OR "got me into" OR "made me interested" OR "sparked my interest" '
    'OR "because of" OR "thanks to" OR "history class" OR "rabbit hole") '
    '(history OR mythology OR myth OR culture OR historical) -filter:retweets lang:en'
)
GENERIC_X_QUERIES = [
    '("video games" OR "video game") ("taught me" OR "got me into") (history OR mythology) -filter:retweets lang:en',
    '("learned more" OR "learnt more") history ("video games" OR "from games") (school OR class) -filter:retweets lang:en',
    '("history major" OR "history degree" OR "classics degree" OR "classics major") ("because of" OR "thanks to") (game OR games OR "assassin\'s creed" OR "age of empires" OR civilization) -filter:retweets lang:en',
    '("history class" OR "history exam" OR "history test") ("because of" OR "thanks to") ("video game" OR "video games" OR "assassin\'s creed" OR "god of war" OR "civ") -filter:retweets lang:en',
    '(game OR games) ("got me into" OR "sparked my interest in") ("greek mythology" OR "norse mythology" OR "egyptian mythology" OR "chinese mythology" OR "japanese mythology") -filter:retweets lang:en',
    '("wikipedia rabbit hole" OR "rabbit hole") (mythology OR history) ("after playing" OR "because of this game" OR "thanks to this game") -filter:retweets lang:en',
    '("after playing") ("looked up" OR "researching" OR "reading about" OR "googling") (history OR mythology OR "real history") -filter:retweets lang:en',
    '("history teacher" OR "history professor") ("video game" OR "video games" OR "assassin\'s creed") (class OR students OR lesson) -filter:retweets lang:en',
    '(game OR games) ("made me want to visit" OR "inspired me to visit" OR "made me visit") (museum OR greece OR egypt OR japan OR rome OR norway OR china) -filter:retweets lang:en',
    '("everything i know about" OR "all i know about") (history OR mythology) ("video games" OR "from games" OR "assassin\'s creed" OR "god of war" OR "age of empires") -filter:retweets lang:en',
    '("journey to the west") ("black myth" OR wukong) ("reading" OR "read" OR "got me into" OR "learned") -filter:retweets lang:en',
    '("discovery tour") (learned OR taught OR class OR students OR educational) -filter:retweets lang:en',
]

# Second-pass, higher-precision X queries (added after reviewing first-pass yield)
GENERIC_X_QUERIES_2 = [
    '("taught me more") (history OR mythology) (school OR class OR teacher OR textbook) (game OR games OR "assassin\'s creed" OR "age of empires" OR civ OR "god of war") -filter:retweets lang:en',
    '("i learned" OR "i learnt" OR "learned so much") ("from playing" OR "by playing" OR "while playing") (history OR mythology OR geography OR culture) -filter:retweets lang:en',
    '("the reason i" OR "why i") ("love history" OR "got into history" OR "studied history" OR "study history" OR "love mythology" OR "got into mythology" OR "majored in history") (game OR games OR gaming) -filter:retweets lang:en',
    '(mythology) ("obsessed with" OR obsession OR hyperfixation) ("because of" OR "thanks to" OR blame) (hades OR "god of war" OR persona OR smite OR "age of mythology" OR "assassin\'s creed") -filter:retweets lang:en',
    '("history teacher" OR "history professor" OR "classics professor") (surprised OR impressed OR asked) (knew OR "how did you know") (game OR games OR "assassin\'s creed" OR "age of empires" OR "god of war") -filter:retweets lang:en',
    '("knew the answer" OR aced OR passed) (history OR mythology OR geography) ("because of" OR "thanks to") (game OR games OR "god of war" OR "assassin\'s creed" OR "age of empires" OR civ OR "europa universalis") -filter:retweets lang:en',
    '("age of empires" OR "age of mythology" OR "civilization" OR "total war" OR "crusader kings" OR "europa universalis") ("as a kid" OR "growing up" OR childhood) (history OR mythology) (love OR interest OR learned OR taught) -filter:retweets lang:en',
    '("god of war" OR hades OR "assassin\'s creed odyssey" OR "immortals fenyx") ("made me" OR "got me") (read OR reading OR research OR researching OR study OR "look up") ("greek mythology" OR "norse mythology" OR iliad OR odyssey OR edda) -filter:retweets lang:en',
    '("ghost of tsushima" OR "sekiro" OR "nioh" OR okami OR "rise of the ronin") ("made me" OR "got me") (read OR research OR study OR learn OR interested) (japanese OR japan) (history OR mythology OR culture OR folklore) -filter:retweets lang:en',
    '("black myth" OR wukong) ("made me" OR "got me" OR "inspired me") (read OR learn OR research OR interested) (chinese OR "journey to the west") -filter:retweets lang:en',
    '("kingdom come" OR "pentiment" OR "crusader kings" OR "manor lords") ("made me" OR "got me" OR taught) (medieval) (history OR research OR read OR interested) -filter:retweets lang:en',
    '("my kid" OR "my son" OR "my daughter" OR "my students") (learned OR learning OR knows OR "interested in") (history OR mythology) ("because of" OR "thanks to" OR from) ("video game" OR "video games" OR "assassin\'s creed" OR "god of war" OR civilization OR minecraft) -filter:retweets lang:en',
    '("video games" OR gaming) ("gave me" OR "sparked") ("love of history" OR "love for history" OR "interest in history" OR "passion for history" OR "love of mythology" OR "interest in mythology") -filter:retweets lang:en',
    '("historically inaccurate" OR "not accurate" OR inaccurate) ("but it got me" OR "but it made me" OR "still got me" OR "still made me") (history OR mythology) -filter:retweets lang:en',
]


def game_aliases(max_aliases: int = 2):
    for key, name, aliases, cat, cultures, topics in GAMES:
        yield key, name, aliases[:max_aliases], cat, cultures, topics
