"""Builds every HTML page of tinytapkidsstudio.com.

    python tools/build.py

Edit the settings below, then re-run. Everything is plain static HTML in this folder.
- CONTACT: the public email shown on the site and in every privacy policy.
- GAMES: one entry per game. When a game goes live on Google Play, change its status to "live".
  The Play link is built from the package name, so nothing else needs to change.
- TOP, TYPES, KIDS: which games are in the showcase and which group each game is in.
  Layout is css/home.css and js/home.js. Privacy pages use css/site.css.
- POLICY_SOURCES: the existing per-app privacy policies that get republished under /privacy/<slug>/.
  Any other email address or *.github.io link inside them is replaced with CONTACT / the domain.
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
GAMES_DIR = os.path.dirname(SITE)

DOMAIN = "tinytapkidsstudio.com"
STUDIO = "Tiny Tap Kids Studio"
# Public contact address. Placeholder until the studio mailbox/forwarding exists (see README.md).
CONTACT = "hello@tinytapkidsstudio.com"
# Never-expiring invite to the studio Discord. Discord is 13+, so link it only from the 13+ section, never from kids pages.
DISCORD = "https://discord.gg/BdrPuJ66Pu"
YEAR = 2026

PLAY = "https://play.google.com/store/apps/details?id={}"
APP_STORE = "https://apps.apple.com/app/id{}"

# status: live | testing     ios: "review" while Apple is reviewing it, "live" once it is on the App Store
# installs: public Google Play number, shown on the top games.     trailer: YouTube video id ("" if none yet)
# shots: alt text for img/shots/<slug>-1.webp, -2.webp and so on.  Banner: img/key/<slug>.webp (1024x500)
# Privacy page wording is maintained by hand under /privacy/<slug>/; do not regenerate those files from here.
GAMES = [
    dict(slug="stick-city-z", name="Stick City Z", pkg="com.tinytapkids.stickcityz", status="live",
         ios="review", ios_id="6848963757",
         genre="Zombie brawler", installs="10K+", trailer="rwQmaPbDVh8",
         line="Stickman heroes vs. a zombie city.",
         desc="Smash the horde, drive, glide and topple giants. Climb buildings, leap across rooftops and fight through the city with cartoon ink-splat action.",
         shot_size=(1280, 589), shots=["Smashing the zombie horde", "Zombie dogs, chargers and crows", "Toppling a giant zombie boss", "Fighting with a flamethrower", "Picking a stickman hero", "A building collapsing"]),
    dict(slug="ink-heroes", name="Ink Heroes", pkg="com.tinytapkids.inkheroes", status="live",
         ios="review", ios_id="6836121402",
         genre="Side-scroller", installs="10K+", trailer="A3PWziRz6bU",
         line="Eight doodled heroes against the ink spill.",
         desc="Swap between eight sketchbook heroes on the fly, draw your own bridges, and splat homework bosses across 300 notebook pages. Then keep going in Endless mode.",
         shot_size=(1280, 589), shots=["Swapping heroes mid-fight", "Drawing a bridge with the pencil", "Battling a giant ink boss", "Finishing a boss with math homework", "Freezing every Inkling on the page", "Fighting on when the lights go out"]),
    dict(slug="deep-glow", name="Deep Glow", pkg="com.tinytapkids.deepglow", status="live",
         ios="review", ios_id="6845865799",
         genre="Ocean dive", installs="10K+", trailer="JV4EZYh9T1g",
         line="Your light is your life. How deep can you go?",
         desc="Guide a glowing jellyfish into the abyss. Collect pearls, dodge the dark and dive deeper every time, with a weekly Trench leaderboard to climb.",
         shot_size=(640, 1138), shots=["A jellyfish drifting through sunlit water", "A golden surge of light", "Drifting past ghostly jellyfish", "A leviathan rising out of the dark", "The burning red Trench", "The Deep Glow title screen"]),
    dict(slug="kaiju-rampage", name="Kaiju Rampage", pkg="com.tinytapkids.kaijurampage", status="live",
         genre="Monster roguelite", installs="5K+", trailer="4Q9B-3qyJ7Q",
         line="Become the kaiju. Stomp the city.",
         desc="Survive the army and beat giant bosses in a one-thumb monster roguelite with upgrades, new monsters and a Titan Mech to topple.",
         shot_size=(640, 1391), shots=["A legendary ultimate attack", "A signature special move", "Smashing the army", "Four games in one", "Outrunning the kaiju", "Choosing a kaiju look"]),
    dict(slug="fudders-ngmi", name="Fudders NGMI", pkg="com.tinytapkids.fuddersngmi", status="live",
         genre="Parody action", installs="1K+", trailer="c5nBzFfQjbQ",
         line="Three crypto parody games in one.",
         desc="Play as the Fudders, a crew of lovable losers, and survive the Hype Army across a bull-market city. Not financial advice.",
         shot_size=(640, 1138), shots=["The hub with three games", "Growing to the moon", "Chasing the whale"]),
    dict(slug="doodle-derby", name="Doodle Derby: Build & Battle", pkg="com.tinytapkids.doodlederby", status="live",
         ios="review", ios_id="6847634413",
         genre="Build & battle", installs="1K+", trailer="PE3OkVoViuU",
         line="Build a doodle cart, then watch it fight.",
         desc="Bolt on wheels, weapons and gadgets from a box of school supplies, take on carts built by other players and climb the weekly leagues.",
         shot_size=(1280, 720), shots=["Building a doodle cart", "A cart fighting on its own", "Testing a cart on a practice dummy", "Tuning the wheels", "Battling a cart built by another player"]),
    dict(slug="brick-blast-rocket", name="Brick Blast Rocket", pkg="com.tinytapkids.brickblast", status="live",
         genre="Brick breaker", installs="", trailer="",
         line="Aim, shoot and smash candy bricks in space.",
         desc="A rocket-powered brick breaker with 4 worlds, 42 levels, boss battles, Endless mode and a Daily Challenge.",
         shot_size=(640, 1138), shots=["Aiming at candy bricks", "A fiery brick level", "A rainbow wall of bricks", "Backup arriving", "The rocket shop", "The world map"]),
    dict(slug="orbit-bowl", name="Orbit Bowl: Planet Merge", pkg="com.tinytapkids.gravitybowl", status="testing",
         genre="Merge puzzle", installs="", trailer="2L-qpsWTDg8",
         line="Merge planets until you make a black hole.",
         desc="Drop space objects into a glass bowl and merge them. Every piece has its own gravity, so piles lean, clump and swirl.",
         shot_size=(640, 1138), shots=["Smiling planets piling up in a bowl", "Making a black hole", "Hitting the sun for bonus points", "A combo with Saturn", "The home screen with every mode", "The galaxy map"]),
    dict(slug="cosmo-courier", name="Cosmo Courier: Deep Drift", pkg="com.tinytapkids.rocketcourier", status="testing",
         genre="Space arcade", installs="", trailer="KM_WN814P7s",
         line="How far from home can you drift?",
         desc="Ride gravity through endless space. Slingshot around planets, land your rocket softly for 3 stars and deliver packages before time runs out.",
         shot_size=(640, 1138), shots=["Drifting between ocean planets", "A meteor shower past a ringed planet", "A black hole and a gas giant", "Landing on the Storm Giant", "A three-star landing", "Courier Run"]),
    dict(slug="glowfin", name="Glowfin: Into the Deep", pkg="com.tinytapkids.glowfin", status="testing",
         genre="Eat & grow", installs="", trailer="FeZqm47DCaw",
         line="Start as a minnow. Become a Glow Dragon.",
         desc="Eat smaller fish, dodge bigger ones and explore a vast ocean while you fill your Fishdex with 1,000 species.",
         shot_size=(640, 1138), shots=["A whole ocean to explore", "Eating and growing", "Finding a rare fish", "A giant of the deep", "Diving into the dark", "The Fishdex"]),
    dict(slug="lanternwisp", name="Lanternwisp: The Ember Vale", pkg="com.tinytapkids.lanternfall", status="testing",
         genre="Story RPG", installs="", trailer="",
         line="Relight the Ember Lantern.",
         desc="A story-driven action RPG. Ride Burr the Bramblehorn, explore caves full of champions and mimics, and dig up buried treasure across the Vale.",
         shot_size=(1280, 720), shots=["Wren and the Ember Lantern", "Riding Burr the Bramblehorn", "Fast combat", "The hollow guardian", "A cave of champions and mimics", "Digging up treasure"]),
    dict(slug="dino-smash-city", name="Dino Smash City", pkg="com.tinytapkids.dinosmash", status="live",
         genre="Pretend play", installs="100+", trailer="7lTRLF35HMw",
         line="Go giant in a toy city!",
         desc="Stomp around as a friendly dino: kick, grab, go bowling, pop barrels, dress up your dinos and collect stickers.",
         shot_size=(1280, 720), shots=["Smashing the city as a giant dino", "A Dino Park safari", "Feeding and splashing the dinos", "Ten dinos to play", "Candy Land", "Floaty jumps on the Moon"]),
    dict(slug="kids-fun-games", name="Kids Fun Games", pkg="com.tinytapkids.kidsgames", status="live",
         genre="Learning & play", installs="100+", trailer="ChgxeEUG35E",
         line="13 games in one toy box.",
         desc="Dig and build, wash things clean, drive 3D toy trains, feed the monster, build words, draw and trace. Every game is open to everyone.",
         shot_size=(640, 1138), shots=["The home screen with 13 games", "Digging and driving in a big world", "Washing the mud away", "Building tracks and driving the train", "Feeding the hungry monster", "Counting bubbles and rubber ducks"]),
    dict(slug="christmas-town-fun", name="Christmas Town Fun", pkg="com.tinytapkids.christmastownfun", status="live",
         ios="review", ios_id="6835686301",
         genre="Holiday", installs="500+", trailer="9rYKafOB5cM",
         line="23 cozy Christmas games in one snowy town.",
         desc="Sleigh rides, snowball fun, gingerbread, cookies, tree decorating and an advent calendar to open every day.",
         shot_size=(1280, 589), shots=["Flying Santa's sleigh over Christmas Town", "A friendly snowball fight", "Lighting up the town", "Driving the Christmas train", "Building a snowman", "23 cozy Christmas games in one app"]),
]

# The four games in the big showcase at the top (most installed on Google Play first).
TOP = ["stick-city-z", "ink-heroes", "deep-glow", "kaiju-rampage"]

# Every game sits in exactly one group. The id is also a link: tinytapkidsstudio.com/#arcade
TYPES = [
    dict(id="action", title="Action & battle", blurb="Zombies, giant monsters and doodled heroes.",
         games=["stick-city-z", "kaiju-rampage", "ink-heroes", "fudders-ngmi", "doodle-derby"]),
    dict(id="arcade", title="Arcade & puzzle", blurb="Quick to start, hard to put down.",
         games=["brick-blast-rocket", "orbit-bowl", "cosmo-courier"]),
    dict(id="adventure", title="Ocean & adventure", blurb="Deep water and big worlds to get lost in.",
         games=["deep-glow", "glowfin", "lanternwisp"]),
]
KIDS = ["kids-fun-games", "dino-smash-city", "christmas-town-fun"]

# Existing per-app policies (relative to the GPlay Games folder) -> republished at /privacy/<slug>/
POLICY_SOURCES = {
    "kaiju-rampage": "Kaiju Rampage iOS/privacy-1.1.0.txt",   # 1.1.0 + iPhone/iPad (repo kaiju-rampage, branch ios)
    "brick-blast-rocket": "Brick Blast/brick-blast-privacy-policy.txt",
    "kids-fun-games": "Kids Fun Games 1.9/privacy-1.9.txt",
    "dino-smash-city": "Source/dino-smash/web/privacy.html",
    "christmas-town-fun": "Christmas Town Fun/store/privacy/index.html",
    "deep-glow": "Deep Glow/store/deepglow-privacy/index.html",
    "fudders-ngmi": "Fudders NGMI iOS/privacy.txt",   # Android + iPhone/iPad
}

PLAY_SVG = ('<svg viewBox="0 0 24 26" aria-hidden="true"><path fill="#00d7fe" d="M1 1.2 13.6 13 1 24.8c-.4-.3-.6-.8-.6-1.4V2.6c0-.6.2-1.1.6-1.4z"/>'
            '<path fill="#ffce00" d="m17.8 8.9-4.2 4.1 4.2 4.1 4.8-2.7c1.4-.8 1.4-2.1 0-2.9z"/>'
            '<path fill="#ff3a44" d="M17.8 17.1 13.6 13 1 24.8c.5.5 1.2.5 2.1.1z"/>'
            '<path fill="#00f076" d="M17.8 8.9 3.1 1.1C2.2.6 1.5.7 1 1.2L13.6 13z"/></svg>')


def esc(s):
    return html.escape(s, quote=True)


def page(title, desc, body, depth=0, canonical="", css="site.css", head_extra=""):
    root = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="https://{DOMAIN}/{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://{DOMAIN}/{canonical}">
<meta property="og:image" content="https://{DOMAIN}/img/social.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1030">
<link rel="icon" type="image/png" sizes="32x32" href="{root}favicon-32.png">
<link rel="apple-touch-icon" href="{root}favicon-180.png">
<link rel="stylesheet" href="{root}css/{css}">{head_extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{root or './'}"><img src="{root}favicon-180.png" alt="" width="40" height="40">{STUDIO}</a>
    <nav class="nav" aria-label="Main">
      <a href="{root}#top">Top games</a>
      <a href="{root}#older">Ages 13+</a>
      <a href="{root}#kids">Kids</a>
      <a href="{root}privacy/">Privacy</a>
      <a href="{root}#contact">Contact</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div>
      <p><strong style="color:#fff">{STUDIO}</strong> · Small taps, big adventures.</p>
      <p>© {YEAR} {STUDIO} LLC. All rights reserved.</p>
    </div>
    <div>
      <p><a href="{root}privacy/">Privacy policy</a> · <a href="mailto:{CONTACT}">{CONTACT}</a></p>
      <p>Google Play and the Google Play logo are trademarks of Google LLC. App Store, iPhone and iPad are trademarks of Apple Inc.</p>
    </div>
  </div>
</footer>
</body>
</html>
"""


# Slugs that already have a /privacy/<slug>/ page. Keep this in sync with
# the files on disk; do not use it to rewrite those pages.
PRIVACY_PAGES = {
    "kaiju-rampage", "brick-blast-rocket", "kids-fun-games", "dino-smash-city",
    "christmas-town-fun", "deep-glow", "ink-heroes", "stick-city-z",
    "fudders-ngmi", "lanternwisp", "doodle-derby", "glowfin", "gravity-bowl", "orbit-bowl",
    "cosmo-courier", "nova-seed",
}


PHONE_SVG = ('<svg viewBox="0 0 24 26" aria-hidden="true"><rect x="5" y="1.5" width="14" height="23" rx="3.5" fill="none" '
             'stroke="currentColor" stroke-width="2"/><path d="M10 21h4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>')
BY_SLUG = {g["slug"]: g for g in GAMES}


def store_buttons(g):
    if g["status"] == "live":
        out = (f'<a class="store" href="{PLAY.format(g["pkg"])}" target="_blank" rel="noopener" '
               f'aria-label="Get {esc(g["name"])} on Google Play">{PLAY_SVG}<span><small>Get it on</small>Google Play</span></a>')
    else:
        out = f'<span class="store soon">{PLAY_SVG}<span><small>Coming soon to</small>Google Play</span></span>'
    if g.get("ios") == "live":
        out += (f'<a class="store" href="{APP_STORE.format(g["ios_id"])}" target="_blank" rel="noopener" '
                f'aria-label="Download {esc(g["name"])} on the App Store">{PHONE_SVG}<span><small>Download on the</small>App Store</span></a>')
    return f'<span class="stores">{out}</span>'


def chips(g):
    out = [f'<span class="chip kind">{esc(g["genre"])}</span>']
    if g["status"] != "live":
        out.append('<span class="chip soon">In testing</span>')
    if g["slug"] in TOP and g["installs"]:
        out.append(f'<span class="chip">{g["installs"]} installs</span>')
    if g.get("ios") == "review":
        out.append('<span class="chip">iPhone: in review</span>')
    return f'<span class="chips">{"".join(out)}</span>'


def card(slug):
    g = BY_SLUG[slug]
    trailer = '<span class="has-trailer">▶ Trailer</span>' if g["trailer"] else ""
    return f"""        <article class="card" data-soon="{int(g['status'] != 'live')}">
          <button class="open" data-game="{slug}" aria-label="{esc(g['name'])}: trailer and screenshots">
            <span class="art"><img src="img/key/{slug}.webp" alt="" width="1024" height="500" loading="lazy">{trailer}</span>
            <span class="info"><img class="ico" src="img/{slug}-icon.webp" alt="" width="56" height="56" loading="lazy"><span><strong>{esc(g['name'])}</strong><em>{esc(g['line'])}</em></span></span>
          </button>
          <div class="foot">{chips(g)}{store_buttons(g)}</div>
        </article>"""


def build_index():
    placed = [s for t in TYPES for s in t["games"]] + KIDS
    assert sorted(placed) == sorted(BY_SLUG), "every game must be in exactly one group"
    slides = "\n".join(f"""        <div class="slide" data-i="{i}"{' hidden' if i else ''}>
          <img class="key" src="img/key/{s}.webp" alt="{esc(BY_SLUG[s]['name'])} artwork" width="1024" height="500"{' loading="lazy"' if i else ''}>
          <div class="cap"><div><h2>{esc(BY_SLUG[s]['name'])}</h2><p>{esc(BY_SLUG[s]['line'])}</p>{chips(BY_SLUG[s])}</div>
          <div class="btns"><button class="btn yellow" data-game="{s}" data-play="1" aria-label="Watch the {esc(BY_SLUG[s]['name'])} trailer">▶ Watch trailer</button>{store_buttons(BY_SLUG[s])}</div></div>
        </div>""" for i, s in enumerate(TOP))
    thumbs = "\n".join(f'        <button class="thumb" data-i="{i}" aria-pressed="{"false" if i else "true"}">'
                       f'<img src="img/{s}-icon.webp" alt="" width="64" height="64"><span>{esc(BY_SLUG[s]["name"])}</span></button>'
                       for i, s in enumerate(TOP))
    tabs = "\n".join(f'      <button class="tab" data-f="{i}" aria-pressed="{"true" if i == "all" else "false"}">{esc(t)}</button>'
                     for i, t in [("all", "All types")] + [(t["id"], t["title"]) for t in TYPES] + [("soon", "Coming soon")])
    types = "\n".join(f"""    <section class="type" data-type="{t['id']}" id="{t['id']}">
      <h3>{esc(t['title'])}</h3>
      <p>{esc(t['blurb'])}</p>
      <div class="grid">
{chr(10).join(card(s) for s in t['games'])}
      </div>
    </section>""" for t in TYPES)
    # What the game window needs, read by js/home.js.
    data = {g["slug"]: dict(name=g["name"], desc=g["desc"], trailer=g["trailer"], kid=g["slug"] in KIDS, size=g["shot_size"], shots=g["shots"],
                            chips=chips(g), stores=store_buttons(g), privacy=g["slug"] in PRIVACY_PAGES) for g in GAMES}
    body = f"""<section class="hero" id="top">
  <div class="wrap">
    <h1>Small taps. <span>Big adventures.</span></h1>
    <p class="lead">Mobile games from a tiny independent studio. These are the four people play most.</p>
    <div class="stage" id="games">
      <div>
{slides}
      </div>
      <div class="thumbs" role="group" aria-label="Top games">
{thumbs}
      </div>
    </div>
  </div>
</section>

<section class="group older" id="older">
  <div class="wrap">
    <div class="ghead"><span class="age">13+</span><div><h2>For teens and grown-ups</h2><p>Free to play. Tap any game for its trailer and screenshots.</p></div></div>
    <div class="tabs" role="group" aria-label="Game type">
{tabs}
    </div>
{types}
    <div class="community" id="discord"><div><h3>Join our Discord</h3><p>Get game news, find a clan, and share bugs and ideas. Discord is for ages 13 and up.</p></div><a class="btn yellow" href="{DISCORD}" rel="noopener">Join the Discord</a></div>
  </div>
</section>

<section class="kids" id="kids">
  <div class="wrap">
    <div class="ghead"><span class="age">Kids</span><div><h2>For little hands</h2><p>Big buttons, no reading needed, and you can't really lose.</p></div></div>
    <ul class="promise"><li>No ads</li><li>No tracking</li><li>Purchases behind a grown-up check</li></ul>
    <div class="grid">
{chr(10).join(card(s) for s in KIDS)}
    </div>
  </div>
</section>

<section class="about" id="about">
  <div class="wrap row">
    <img class="logo" src="img/logo.webp" alt="{STUDIO} logo" width="200" height="200" loading="lazy">
    <div><h2>A tiny studio with a big toy box</h2><p>We're a small independent studio. We build every game ourselves, and every one is tested on real phones before it ships.</p></div>
    <div class="contact" id="contact"><h3>Say hello</h3><p>A bug, an idea for a level, or a privacy question? Parents are always welcome.</p><a href="mailto:{CONTACT}">{CONTACT}</a></div>
  </div>
</section>

<dialog id="game" aria-labelledby="gname"><div class="xw"><button class="x" data-close aria-label="Close">✕</button></div><div id="gbody"></div></dialog>
<dialog id="box" aria-label="Screenshot"><button class="x" data-close aria-label="Close">✕</button><div class="in"><img id="big" alt=""></div><button class="ar" id="pv" aria-label="Previous screenshot">‹</button><span id="cnt" aria-live="polite"></span><button class="ar" id="nx" aria-label="Next screenshot">›</button></dialog>
<script id="games-data" type="application/json">{json.dumps(data, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>
<script src="js/home.js" defer></script>"""
    names = [BY_SLUG[s]["name"] for s in TOP] + ["Kids Fun Games", "Dino Smash City"]
    return page(f"{STUDIO}: mobile games for kids, teens and grown-ups",
                f"Mobile games from {STUDIO}: {', '.join(names)} and more. Watch the trailers and get them on Google Play.",
                body, css="home.css",
                head_extra='\n<link rel="preload" href="fonts/RussoOne-Regular.ttf" as="font" type="font/ttf" crossorigin>')


# ---------- privacy policies ----------

URL_RE = re.compile(r'(https?://[^\s<>)"]+[^\s<>)".,;:])')
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+\w")
OLD_SITE_RE = re.compile(r"(https?://)?[\w-]+\.github\.io")
LINK_PHRASES = {  # phrases in the text policies that lost their links
    "How Google uses information from sites or apps that use its services": "https://policies.google.com/technologies/partner-sites",
    "Google Mobile Ads SDK data disclosure": "https://developers.google.com/admob/android/privacy/play-data-disclosure",
}


def scrub(s):
    """Swap any personal email / old github.io site for the studio's public details."""
    s = EMAIL_RE.sub(CONTACT, s)
    return OLD_SITE_RE.sub(f"https://{DOMAIN}", s)


def linkify(s):
    s = URL_RE.sub(lambda m: f'<a href="{m.group(1)}">{m.group(1)}</a>', s)
    return s.replace(CONTACT, f'<a href="mailto:{CONTACT}">{CONTACT}</a>')


def txt_to_html(text):
    text = scrub(text).replace("\r\n", "\n")
    blocks = [b for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    title = blocks.pop(0).strip()
    out = []
    for b in blocks:
        lines = [l.rstrip() for l in b.split("\n") if l.strip()]
        first = lines[0].strip()
        if len(lines) == 1 and re.match(r"^[A-Z][\w ]{1,20}:\s", first) and not re.match(r"^\d", first):
            out.append(f'<p class="meta">{linkify(esc(first))}</p>')  # "Developer: ...", "Effective date: ..."
            continue
        if len(lines) == 1 and (re.match(r"^\d+\.\s", first) or (len(first) < 50 and not first.endswith((".", ":")))):
            out.append(f"<h2>{esc(first)}</h2>")
            continue
        if first.startswith("•"):
            items = []
            for l in lines:
                if l.strip().startswith("•"):
                    items.append(l.strip()[1:].strip())
                else:
                    items[-1] += " " + l.strip()
            if all(i.count(" | ") >= 2 for i in items):  # "a | b | c" rows -> table
                rows = [[c.strip() for c in i.split(" | ")] for i in items]
                head = "".join(f"<th>{esc(c)}</th>" for c in rows[0])
                trs = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
                out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{trs}</tbody></table>")
            else:
                out.append("<ul>" + "".join(f"<li>{linkify(esc(i))}</li>" for i in items) + "</ul>")
            continue
        if len(lines) > 1 and all(re.match(r"^[A-Z][\w ]{1,20}:\s", l.strip()) for l in lines):
            out.append('<p class="meta">' + "<br>".join(linkify(esc(l.strip())) for l in lines) + "</p>")
            continue
        parts = []
        for l in lines:
            if l.startswith("  ") and parts:
                parts.append("<br>" + linkify(esc(l.strip())))
            else:
                parts.append(linkify(esc(l.strip())))
        para = " ".join(parts).replace(" <br>", "<br>")
        for phrase, url in LINK_PHRASES.items():
            if phrase in para and url not in para:
                para = para.replace(phrase, f'<a href="{url}">{phrase}</a>', 1)
        out.append(f"<p>{para}</p>")
    return title, "\n".join(out)


def html_to_html(src):
    src = scrub(src)
    title = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", src, re.S).group(1)).strip()
    body = re.search(r"<body[^>]*>(.*)</body>", src, re.S).group(1)
    body = re.sub(r"<(style|script)\b.*?</\1>", "", body, flags=re.S)
    body = re.sub(r"<h1[^>]*>.*?</h1>", "", body, count=1, flags=re.S)
    # unwrap a <main>/<article>/<div class=wrap> container so our layout applies
    body = re.sub(r"</?(main|article)[^>]*>", "", body)
    # plain-text emails -> mailto links (leave ones that are already links)
    parts = re.split(r"(<a\b.*?</a>)", body, flags=re.S)
    body = "".join(p if p.startswith("<a") else p.replace(CONTACT, f'<a href="mailto:{CONTACT}">{CONTACT}</a>') for p in parts)
    return title, body.strip()


def build_policies():
    os.makedirs(os.path.join(SITE, "privacy"), exist_ok=True)
    by_slug = {g["slug"]: g for g in GAMES}
    for slug, rel in POLICY_SOURCES.items():
        g = by_slug[slug]
        with open(os.path.join(GAMES_DIR, rel), encoding="utf-8") as f:
            src = f.read()
        title, content = (html_to_html(src) if rel.endswith(".html") else txt_to_html(src))
        leftover = set(EMAIL_RE.findall(content)) - {CONTACT}
        assert not leftover and ".github.io" not in content, (slug, leftover)
        body = f"""<article class="doc">
  <p class="crumbs"><a href="../">← All privacy policies</a></p>
  <h1>{esc(g['name'])} privacy policy</h1>
{content}
</article>"""
        d = os.path.join(SITE, "privacy", slug)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(page(f"{g['name']} privacy policy · {STUDIO}", f"Privacy policy for the {g['name']} app by {STUDIO}.",
                         body, depth=2, canonical=f"privacy/{slug}/"))
        print("policy", slug, "<-", title)

    items = []
    for g in GAMES:
        if g["slug"] in POLICY_SOURCES:
            items.append(f'<li><a href="{g["slug"]}/"><img src="../img/{g["slug"]}-icon.webp" alt="" width="44" height="44">'
                         f'<div>{esc(g["name"])}<span>{g["pkg"]}</span></div></a></li>')
    upcoming = ", ".join(g["name"] for g in GAMES if g["slug"] not in POLICY_SOURCES)
    body = f"""<article class="doc">
  <p class="kicker">For parents and players</p>
  <h1>Privacy at {STUDIO}</h1>
  <p class="meta">Effective date: December 20, 2026 · Contact: <a href="mailto:{CONTACT}">{CONTACT}</a></p>

  <p>We make games, not profiles. Most of our games keep everything they save on your device, and our games for children collect no personal information at all. Each app has its own privacy policy below, because each one does slightly different things (for example, some general-audience games show ads from Google AdMob).</p>

  <h2>App privacy policies</h2>
  <ul class="policy-list">
    {chr(10).join(items)}
  </ul>
  <p class="note">Privacy policies for {esc(upcoming)} will be published here before each game is released.</p>

  <h2>Our games for children</h2>
  <p>Kids Fun Games, Dino Smash City and Christmas Town Fun are made for young children and follow the Google Play Families Policy. They have no ads, no analytics, no accounts and no tracking, and they do not collect personal information from anyone. Optional purchases or tips are processed by Google Play and sit behind a parent check that young children cannot complete.</p>

  <h2>This website</h2>
  <p>This website ({DOMAIN}) is a simple information page. It does not use its own cookies, analytics, ads, tracking pixels or social media widgets, and it has no forms or accounts. Like every website, the hosting provider that serves these pages may keep standard technical logs (such as IP address, browser type and the page requested) for security and to keep the site running. We do not use those logs to identify visitors.</p>
  <p>The "Get it on Google Play" buttons are ordinary links. When you follow one, you leave this site and Google's own privacy policy applies.</p>
  <p>Our game trailers are hosted on YouTube. Nothing is loaded from YouTube until you press "Play trailer" or "Watch trailer". When you do, the video plays in YouTube's privacy-enhanced mode, YouTube receives technical information such as your IP address and may store data on your device, and <a href="https://policies.google.com/privacy">Google's privacy policy</a> applies.</p>

  <h2>Children's privacy</h2>
  <p>We do not knowingly collect personal information from children. If you believe a child has sent us personal information, for example by email, contact us and we will delete it.</p>

  <h2>Your questions and requests</h2>
  <p>If you have a question about any of our games or want us to delete an email you sent us, write to <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>

  <h2>Changes</h2>
  <p>If this page or an app's policy changes, we will update it here and change its effective date.</p>
</article>"""
    with open(os.path.join(SITE, "privacy", "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page(f"Privacy · {STUDIO}", f"Privacy policies for {STUDIO} games and website.", body, depth=1, canonical="privacy/"))


def build_misc():
    body = """<article class="doc" style="text-align:center;padding-bottom:40px">
  <p class="kicker">404</p>
  <h1>Oops, this page wandered off!</h1>
  <p class="sub" style="margin:12px auto 24px">Maybe a dino stomped on it. Let's head back home.</p>
  <p><a class="btn btn-yellow" href="/">Back to the games</a></p>
</article>"""
    # 404 is served at any URL depth, so it uses root-absolute paths.
    html404 = page(f"Page not found · {STUDIO}", "Page not found.", body)
    for a, b in [('href="css/', 'href="/css/'), ('href="favicon', 'href="/favicon'), ('src="favicon', 'src="/favicon'),
                 ('href="#', 'href="/#'), ('href="privacy/', 'href="/privacy/'), ('href="./"', 'href="/"')]:
        html404 = html404.replace(a, b)
    files = {
        "404.html": html404,
        "CNAME": DOMAIN + "\n",
        "robots.txt": f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n",
        "sitemap.xml": '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                       + "".join(f"  <url><loc>https://{DOMAIN}/{p}</loc></url>\n"
                                 for p in ["", "privacy/"] + [f"privacy/{s}/" for s in POLICY_SOURCES])
                       + "</urlset>\n",
        ".nojekyll": "",
    }
    # AdMob app-ads.txt: the studio's AdMob publisher line (same for every AdMob app).
    with open(os.path.join(GAMES_DIR, "Brick Blast", "app-ads.txt"), encoding="utf-8") as f:
        files["app-ads.txt"] = f.read().strip() + "\n"
    for name, text in files.items():
        with open(os.path.join(SITE, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


if __name__ == "__main__":
    import sys
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    if only in ("all", "index"):
        with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(build_index())
        print("built index.html")
    if only == "all":
        build_policies()
        build_misc()
        print("built privacy, 404, CNAME, robots, sitemap, app-ads.txt")
