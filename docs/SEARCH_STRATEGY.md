# Search strategy - Learning from Play (LfP) Corpus v1.0

All searches were run on 2026-12-10 (UTC). This file is generated from `scripts/config.py` and the cached raw responses.

## Collection routes

| route | tool / endpoint | queries or threads | raw results (before de-duplication) |
|---|---|---|---|
| Reddit posts | Monid: crawl4ai `/reddit/search` (limit 100, all time) | 1082 | 54540 |
| Reddit comments (search) | Monid: scrapecreators `/reddit/search` filter=comments | 165 | 1020 |
| Reddit comment threads | Monid: crawl4ai `/reddit/post-comments` (top, up to 500 per page) | 1351 | 58843 |
| YouTube videos | Monid: sft/free/youtube/search, litescrape/youtube/search | 245 | 4376 |
| YouTube comments | Monid: crawl4ai `/youtube/comments` (top comments; up to 100 per video, up to 300 for learning-prompt videos) | 1044 | 81088 |
| TikTok videos | Monid: anyapi/tiktok.search_keyword | 240 | 4644 |
| TikTok comments | Monid: scrapecreators `/tiktok/video-comments` (first page) | 300 | 8404 |
| X posts | TwitterAPI.io `/twitter/tweet/advanced_search` (Top and Latest) | 248 | 9015 |

## Games and series used as search anchors

| game / series | category | cultures | search aliases | topic terms |
|---|---|---|---|---|
| God of War | myth | Norse, Greek | god of war | norse mythology; greek mythology |
| Assassin's Creed Odyssey | myth+history | Greek | assassin's creed odyssey; ac odyssey | greek mythology; ancient greece |
| Assassin's Creed Origins | myth+history | Egyptian | assassin's creed origins; ac origins | egyptian mythology; ancient egypt |
| Assassin's Creed Valhalla | myth+history | Norse | assassin's creed valhalla; ac valhalla | norse mythology; vikings |
| Black Myth: Wukong | myth | Chinese | black myth wukong; wukong | journey to the west; chinese mythology |
| Okami | myth | Japanese | okami | japanese mythology; shinto |
| Hades | myth | Greek | hades game; hades supergiant | greek mythology |
| Age of Mythology | myth | Greek, Norse, Egyptian | age of mythology | mythology |
| Immortals Fenyx Rising | myth | Greek | immortals fenyx rising | greek mythology |
| Smite | myth | Multiple | smite | mythology; gods |
| Hellblade: Senua's Sacrifice | myth | Norse, Celtic | hellblade | norse mythology; celtic |
| Persona / Shin Megami Tensei | myth | Multiple | persona; shin megami tensei | mythology; demons mythology |
| Ghost of Tsushima | history | Japanese | ghost of tsushima | japanese history; samurai history |
| Fate/Grand Order | myth+history | Multiple | fate grand order; fgo | mythology; history |
| Genshin Impact | myth | Multiple | genshin impact | mythology; culture |
| Never Alone (Kisima Ingitchuna) | myth | Inupiaq | never alone game | inupiat culture; indigenous |
| Titan Quest | myth | Greek, Egyptian, Chinese | titan quest | mythology |
| Jotun / Valheim | myth | Norse | valheim; jotun game | norse mythology |
| Raji: An Ancient Epic | myth | Hindu | raji an ancient epic | hindu mythology; indian mythology |
| Nioh / Sekiro | myth+history | Japanese | nioh; sekiro | japanese history; yokai |
| Dynasty Warriors / Three Kingdoms | history | Chinese | dynasty warriors; total war three kingdoms | three kingdoms history; chinese history |
| The Witcher | myth | Slavic | witcher 3; the witcher | slavic mythology; slavic folklore |
| Elden Ring / Skyrim (myth-inspired) | myth-inspired | Norse, Celtic | skyrim; elden ring | norse mythology; mythology |
| Stray Gods / Apotheon | myth | Greek | stray gods; apotheon | greek mythology |
| Total War Saga: Troy | myth+history | Greek | total war troy | iliad; trojan war |
| Assassin's Creed (series) | history | Multiple | assassin's creed; assassins creed | history |
| Assassin's Creed II / Ezio trilogy | history | Italian Renaissance | assassin's creed 2; ezio | renaissance; italian history |
| Assassin's Creed III / Unity | history | French Revolution, American Revolution | assassin's creed unity; assassin's creed 3 | french revolution; american revolution |
| Assassin's Creed Discovery Tour | history | Greek, Egyptian, Norse | discovery tour | history; classroom |
| Sid Meier's Civilization | history | Multiple | civilization game; civ 5 | history; world history |
| Age of Empires | history | Multiple | age of empires | history; medieval history |
| Crusader Kings | history | Medieval | crusader kings | medieval history; history |
| Europa Universalis | history | Early modern | europa universalis; eu4 | history; geography |
| Hearts of Iron | history | WWII | hearts of iron; hoi4 | ww2 history; history |
| Victoria (Paradox) | history | 19th century | victoria 3; victoria 2 | history |
| Total War (series) | history | Multiple | total war; rome total war | history; roman history |
| Kingdom Come: Deliverance | history | Medieval Bohemia | kingdom come deliverance | medieval history; czech history |
| Pentiment | history | Early modern Germany | pentiment | history; reformation |
| Red Dead Redemption | history | American West | red dead redemption | american history; history |
| The Oregon Trail | history | American West | oregon trail game | history |
| Valiant Hearts / Battlefield 1 | history | WWI | valiant hearts; battlefield 1 | ww1 history; world war 1 |
| Call of Duty / Medal of Honor (WWII) | history | WWII | call of duty ww2; medal of honor | ww2 history |
| 1979 Revolution / This War of Mine | history | Iran, Bosnia | 1979 revolution black friday; this war of mine | history |
| L.A. Noire / Mafia | history | 20th-century US | la noire; mafia definitive edition | history |
| Rise of the Ronin / Like a Dragon: Ishin | history | Bakumatsu Japan | rise of the ronin; like a dragon ishin | japanese history; bakumatsu |
| Ryse / Imperator / Rome games | history | Roman | ryse son of rome; imperator rome | roman history |
| Pharaoh / Caesar / Anno city-builders | history | Egyptian, Roman | pharaoh game; caesar 3 | history; ancient egypt |
| Carmen Sandiego / edutainment | history | Multiple | carmen sandiego | geography; history |
| World of Tanks / War Thunder | history | WWII | war thunder; world of tanks | history; tank history |
| Mount & Blade / Manor Lords | history | Medieval | mount and blade; manor lords | medieval history |

The list anchors the *search*; it does not limit the corpus. Any game an author credits is recorded in `games_as_written`.

## Query templates

`{g}` = game alias, `{t}` = topic term.

**Reddit posts** (each template x up to 2 aliases x up to 2 topic terms):

- `"{g}" taught me {t}`
- `"{g}" got me into {t}`
- `"{g}" made me interested in {t}`
- `"{g}" learned {t}`
- `"{g}" sparked interest {t}`
- `"{g}" history class`
- `"{g}" educational learned real history`

**Reddit posts, generic** (each run with sort = relevance, top, comments):

- `video games taught me history`
- `video game taught you history`
- `games that taught you history`
- `what game taught you the most history`
- `learned more history from video games than school`
- `games got you into history`
- `game got me into mythology`
- `games that got you into mythology`
- `video games taught me mythology`
- `learned mythology from video games`
- `game sparked interest in history`
- `game sparked my interest in mythology`
- `video game made me want to study history`
- `history major because of video game`
- `history degree because of video games`
- `video game helped me in history class`
- `passed history exam thanks to video game`
- `history teacher used video game in class`
- `games made you research real history`
- `wikipedia rabbit hole after playing game history`
- `learned about a culture from a video game`
- `video game made me appreciate culture`
- `video game inspired me to visit museum`
- `video game inspired travel historical site`
- `games taught me geography`
- `video games taught me geography history`
- `games that teach mythology`
- `educational value of historical video games`
- `games gave me wrong idea about history`
- `historical inaccuracy game misconception learned`
- `what did you learn from video games`
- `what game taught you something real`
- `game made me read the book mythology`
- `read journey to the west because of game`
- `read the iliad because of game`
- `read the edda because of god of war`
- `started learning japanese history because of game`
- `game got me interested in ancient greece`
- `game got me interested in ancient egypt`
- `game got me interested in vikings norse`
- `game got me into chinese mythology`
- `paradox games taught me history geography`
- `video games historical knowledge surprised teacher`
- `knew the answer in class because of video game`
- `video games learn history adult`
- `kids learning history from video games`
- `my son learned history from video game`
- `mythology knowledge comes from video games`

**Reddit posts, subreddit-scoped** (query @ subreddit; sort = relevance, top):

`video games taught` @ r/history, `video game got me into history` @ r/history, `video games` @ r/AskHistorians, `learned from video game` @ r/AskHistorians, `video game` @ r/mythology, `game got me into` @ r/mythology, `god of war` @ r/norsemythology, `video game` @ r/norsemythology, `video game` @ r/GreekMythology, `hades got me into` @ r/GreekMythology, `game` @ r/ChineseMythology, `wukong` @ r/ChineseMythology, `taught me history` @ r/gaming, `learned history` @ r/gaming, `mythology learned` @ r/gaming, `history learned` @ r/patientgamers, `taught me` @ r/truegaming, `learn history` @ r/truegaming, `game taught you history` @ r/AskReddit, `video game taught you` @ r/AskReddit, `learned from video games` @ r/AskReddit, `video game history class` @ r/AskReddit, `video games` @ r/historyteachers, `assassin's creed` @ r/historyteachers, `video game` @ r/Teachers, `taught me history` @ r/paradoxplaza, `learned history` @ r/civ, `taught me history` @ r/totalwar, `learned history` @ r/assassinscreed, `got me into history` @ r/assassinscreed, `discovery tour` @ r/assassinscreed, `norse mythology learned` @ r/GodofWar, `got me into mythology` @ r/GodofWar, `journey to the west` @ r/BlackMythWukong, `chinese culture learned` @ r/BlackMythWukong, `mythology` @ r/HadesTheGame, `got me into greek mythology` @ r/HadesTheGame, `history` @ r/ghostoftsushima, `japanese mythology` @ r/Okami, `history learned` @ r/kingdomcome, `history` @ r/CrusaderKings, `learned history` @ r/eu4, `history learned` @ r/aoe2, `video games` @ r/AskAnthropology, `video games` @ r/ancientrome, `video game` @ r/ancientegypt, `video game` @ r/ancientgreece, `video games` @ r/MedievalHistory, `video game` @ r/classics

**Reddit comment search:**

- `"{g}" "taught me" history`
- `"{g}" "got me into" {t}`
- `"{g}" "learned more" {t}`
- `"video games" "taught me" history`
- `"games" "got me into" mythology`
- `"game" "got me into" history`
- `"because of" "video game" "history major"`
- `"video game" "history class" "already knew"`
- `"learned more" history "from video games" school`
- `"wikipedia" "rabbit hole" game mythology`
- `"game" "made me" read mythology`
- `"game" "sparked my interest" history`
- `"game" "sparked my interest" mythology`
- `"video games" "history teacher"`
- `"games" "interest in history" started`
- `"game" "made me want to visit" history`
- `"game" "made me appreciate" culture`
- `"game" "looked up" "real history"`

**YouTube:**

- `{g} mythology explained`
- `historian reacts {g}`
- `real history behind {g}`
- `{g} historical accuracy`
- `video games that teach history`
- `what video games taught me about history`
- `video games that teach mythology`
- `can video games teach history`
- `learning history through video games`
- `games that got me into mythology`
- `historian reacts video games`
- `classicist reacts video game greek mythology`
- `egyptologist reacts assassin's creed origins`
- `mythology in video games explained`
- `how video games got me into history`
- `history teacher reacts video games`
- `norse mythology expert reacts god of war`
- `journey to the west explained black myth wukong`
- `japanese mythology in okami explained`
- `assassin's creed discovery tour classroom`
- `video games made me love history`
- `historical video games educational value`
- `archaeologist reacts video games`
- `chinese mythology expert reacts black myth wukong`

**TikTok:**

- `{g} taught me {t}`
- `{g} got me into {t}`
- `video games taught me history`
- `games that taught me mythology`
- `video games got me into history`
- `learned history from video games`
- `learned mythology from video games`
- `history class video games knew the answer`
- `history major because of video games`
- `games that teach you history`
- `historian reacts video game`
- `video game got me into greek mythology`
- `video game got me into norse mythology`
- `gamers in history class`
- `when the history teacher mentions assassins creed`
- `things video games taught me`
- `mythology nerd because of video games`
- `history teacher video games classroom`
- `learning about culture through video games`
- `games that made me love history`
- `paradox games history knowledge`
- `civilization game taught me`

**X** (one boolean query per alias, Top and Latest; queries that filled their page limit were re-run to greater depth):

- `"{g}" ("taught me" OR "learned" OR "got me into" OR "made me interested" OR "sparked my interest" OR "because of" OR "thanks to" OR "history class" OR "rabbit hole") (history OR mythology OR myth OR culture OR historical) -filter:retweets lang:en`
- `("video games" OR "video game") ("taught me" OR "got me into") (history OR mythology) -filter:retweets lang:en`
- `("learned more" OR "learnt more") history ("video games" OR "from games") (school OR class) -filter:retweets lang:en`
- `("history major" OR "history degree" OR "classics degree" OR "classics major") ("because of" OR "thanks to") (game OR games OR "assassin's creed" OR "age of empires" OR civilization) -filter:retweets lang:en`
- `("history class" OR "history exam" OR "history test") ("because of" OR "thanks to") ("video game" OR "video games" OR "assassin's creed" OR "god of war" OR "civ") -filter:retweets lang:en`
- `(game OR games) ("got me into" OR "sparked my interest in") ("greek mythology" OR "norse mythology" OR "egyptian mythology" OR "chinese mythology" OR "japanese mythology") -filter:retweets lang:en`
- `("wikipedia rabbit hole" OR "rabbit hole") (mythology OR history) ("after playing" OR "because of this game" OR "thanks to this game") -filter:retweets lang:en`
- `("after playing") ("looked up" OR "researching" OR "reading about" OR "googling") (history OR mythology OR "real history") -filter:retweets lang:en`
- `("history teacher" OR "history professor") ("video game" OR "video games" OR "assassin's creed") (class OR students OR lesson) -filter:retweets lang:en`
- `(game OR games) ("made me want to visit" OR "inspired me to visit" OR "made me visit") (museum OR greece OR egypt OR japan OR rome OR norway OR china) -filter:retweets lang:en`
- `("everything i know about" OR "all i know about") (history OR mythology) ("video games" OR "from games" OR "assassin's creed" OR "god of war" OR "age of empires") -filter:retweets lang:en`
- `("journey to the west") ("black myth" OR wukong) ("reading" OR "read" OR "got me into" OR "learned") -filter:retweets lang:en`
- `("discovery tour") (learned OR taught OR class OR students OR educational) -filter:retweets lang:en`
- `("taught me more") (history OR mythology) (school OR class OR teacher OR textbook) (game OR games OR "assassin's creed" OR "age of empires" OR civ OR "god of war") -filter:retweets lang:en`
- `("i learned" OR "i learnt" OR "learned so much") ("from playing" OR "by playing" OR "while playing") (history OR mythology OR geography OR culture) -filter:retweets lang:en`
- `("the reason i" OR "why i") ("love history" OR "got into history" OR "studied history" OR "study history" OR "love mythology" OR "got into mythology" OR "majored in history") (game OR games OR gaming) -filter:retweets lang:en`
- `(mythology) ("obsessed with" OR obsession OR hyperfixation) ("because of" OR "thanks to" OR blame) (hades OR "god of war" OR persona OR smite OR "age of mythology" OR "assassin's creed") -filter:retweets lang:en`
- `("history teacher" OR "history professor" OR "classics professor") (surprised OR impressed OR asked) (knew OR "how did you know") (game OR games OR "assassin's creed" OR "age of empires" OR "god of war") -filter:retweets lang:en`
- `("knew the answer" OR aced OR passed) (history OR mythology OR geography) ("because of" OR "thanks to") (game OR games OR "god of war" OR "assassin's creed" OR "age of empires" OR civ OR "europa universalis") -filter:retweets lang:en`
- `("age of empires" OR "age of mythology" OR "civilization" OR "total war" OR "crusader kings" OR "europa universalis") ("as a kid" OR "growing up" OR childhood) (history OR mythology) (love OR interest OR learned OR taught) -filter:retweets lang:en`
- `("god of war" OR hades OR "assassin's creed odyssey" OR "immortals fenyx") ("made me" OR "got me") (read OR reading OR research OR researching OR study OR "look up") ("greek mythology" OR "norse mythology" OR iliad OR odyssey OR edda) -filter:retweets lang:en`
- `("ghost of tsushima" OR "sekiro" OR "nioh" OR okami OR "rise of the ronin") ("made me" OR "got me") (read OR research OR study OR learn OR interested) (japanese OR japan) (history OR mythology OR culture OR folklore) -filter:retweets lang:en`
- `("black myth" OR wukong) ("made me" OR "got me" OR "inspired me") (read OR learn OR research OR interested) (chinese OR "journey to the west") -filter:retweets lang:en`
- `("kingdom come" OR "pentiment" OR "crusader kings" OR "manor lords") ("made me" OR "got me" OR taught) (medieval) (history OR research OR read OR interested) -filter:retweets lang:en`
- `("my kid" OR "my son" OR "my daughter" OR "my students") (learned OR learning OR knows OR "interested in") (history OR mythology) ("because of" OR "thanks to" OR from) ("video game" OR "video games" OR "assassin's creed" OR "god of war" OR civilization OR minecraft) -filter:retweets lang:en`
- `("video games" OR gaming) ("gave me" OR "sparked") ("love of history" OR "love for history" OR "interest in history" OR "passion for history" OR "love of mythology" OR "interest in mythology") -filter:retweets lang:en`
- `("historically inaccurate" OR "not accurate" OR inaccurate) ("but it got me" OR "but it made me" OR "still got me" OR "still made me") (history OR mythology) -filter:retweets lang:en`

## Thread harvesting rules

- **Reddit post bodies:** the post search returns body text only for the top results of each query. For posts returned without a body whose title referred to games and to learning, the body was fetched separately (Monid: anyapi `/reddit.post`), capped at 1,000 posts; see `logs/post_body_selection.json`.
- **Reddit threads:** threads were ranked in three tiers and capped at 1,300: (1) the title is itself a history / mythology learning prompt; (2) the title or opening of the body passes the lexical screen and refers to games; (3) generic "what did a game teach you" prompts with at least 150 comments (at most 60 threads). Within tiers, by title match and comment count. Up to 500 top comments per thread, and up to 1,500 for the largest tier-1 threads. See `logs/harvest_selection_reddit.json`.
- **YouTube:** videos whose title or description mention history or mythology vocabulary together with games were selected (capped at 1,100) and their top comments fetched. See `logs/harvest_selection_youtube.json`.
- **TikTok:** up to 300 videos with comments whose caption passed the same test; first page of comments. See `logs/harvest_selection_tiktok.json`.

Every executed query with its parameters, endpoint, timestamp and result is cached under `data/raw/` and listed in `logs/query_manifest.jsonl` and `logs/harvest_manifest.jsonl`.
