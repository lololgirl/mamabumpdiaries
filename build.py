# -*- coding: utf-8 -*-
"""Builds the Mama Bump Diaries static site.
Product data lives in products.txt and is read by the browser at runtime,
so adding a product never needs a rebuild. Rebuild only for structural changes.
Usage:  python3 build.py            (uses the address below)
        SITE_URL=https://x.y/ python3 build.py   to point it somewhere else
"""
import os, io, re, json

SITE = os.environ.get("SITE_URL", "https://lololgirl.github.io/mamabumpdiaries").rstrip("/")
TOKEN = SITE

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='6' fill='%23FCF7F0'/%3E"
           "%3Ccircle cx='16' cy='16' r='6' fill='%238A3A4A'/%3E%3C/svg%3E")

NAV = [("pregnancy.html", "Pregnancy"), ("hospital.html", "Hospital bag"), ("recovery.html", "Recovery"),
       ("feeding.html", "Feeding"), ("bottles.html", "Bottles"), ("sleep.html", "Sleep"),
       ("travel.html", "Travel"), ("top-picks.html", "Top picks")]

FONTS = ("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600"
         "&family=Nunito+Sans:wght@400;600;700;800&display=swap")


def head(title, desc, active, ld_html="", body_class="", noindex=False):
    nav = "".join(
        '<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == active else "", t)
        for h, t in NAV)
    canon = "" if noindex else page_url(active)
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    canon_html = ('<link rel="canonical" href="%s">\n<meta property="og:url" content="%s">' % (canon, canon)) if canon else ""
    return """<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="robots" content="%(robots)s">
%(canon)s
<meta property="og:type" content="website">
<meta property="og:site_name" content="Mama Bump Diaries">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<link rel="icon" href="%(fav)s">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="%(fonts)s">
<link rel="stylesheet" href="styles.css">
%(ld)s
</head>
<body class="%(bc)s">
<a class="sr" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-inner">
    <a class="brand" href="index.html">Mama Bump Diaries<span class="dot" aria-hidden="true"></span></a>
    <nav class="site-nav" aria-label="Sections">%(nav)s</nav>
  </div>
</header>
<main id="main">
""" % dict(title=title, desc=desc, fav=FAVICON, fonts=FONTS, ld=ld_html, nav=nav,
           bc=body_class, canon=canon_html, robots=robots)


def page_url(name):
    return SITE + ("/" if name in ("", "index.html") else "/" + name)


def jsonld(*blocks):
    return "".join('<script type="application/ld+json">%s</script>' %
                   json.dumps(b, ensure_ascii=False, separators=(",", ":"))
                   for b in blocks if b)


def crumbs(active, label):
    return ('<nav class="crumbs wrap" aria-label="Breadcrumb"><a href="index.html">Home</a>'
            '<span class="sep" aria-hidden="true">/</span>'
            '<span aria-current="page">%s</span></nav>' % label)


def crumb_ld(active, label):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": page_url("")},
        {"@type": "ListItem", "position": 2, "name": label, "item": page_url(active)}]}


FAQ_HEAD = {
    "pregnancy.html": "Questions that come up in the third trimester",
    "hospital.html": "What mothers ask before they pack",
    "recovery.html": "The first-two-weeks questions",
    "bottles.html": "Bottle questions, answered",
    "lactation.html": "Questions about the tea and the cookies",
    "sleep.html": "Safe sleep questions",
    "bath.html": "Questions from the side of the tub",
    "play.html": "What a newborn can actually do",
    "travel.html": "Stroller and car seat questions",
    "onthego.html": "Questions about the bag",
    "gd.html": "Questions about the kit",
}


def faq_section(slug):
    qs = FAQS.get(slug) or []
    if not qs:
        return ""
    items = "".join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in qs)
    head_text = FAQ_HEAD.get(slug, "Questions moms actually ask")
    return ('<section class="section"><div class="wrap">'
            '<div class="section-head"><h2>%s</h2></div>'
            '<div class="faq">%s</div></div></section>' % (head_text, items))


def faq_ld(slug):
    qs = FAQS.get(slug) or []
    if not qs:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}


FOOT = """
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <p class="foot-brand">Mama Bump Diaries</p>
        <p class="foot-note">One short list per stage, for the bump, the birth and the first three months.</p>
      </div>
      <ul class="foot-links">
        <li><a href="top-picks.html">Top picks</a></li>
        <li><a href="pregnancy.html">Pregnancy</a></li>
        <li><a href="recovery.html">Recovery</a></li>
        <li><a href="feeding.html">Feeding</a></li>
        <li><a href="sleep.html">Sleep</a></li>
        <li><a href="onthego.html">On the go</a></li>
        <li><a href="about.html">About</a></li>
        <li><a href="disclosure.html">Disclosure and privacy</a></li>
      </ul>
    </div>
    <p class="foot-legal">Mama Bump Diaries is a participant in the Amazon Services LLC Associates Program, an
      affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and
      linking to Amazon.com. As an Amazon Associate I earn from qualifying purchases. Product names and trademarks are
      the property of their owners. Nothing here is medical advice; your OB, midwife or pediatrician knows your situation.</p>
  </div>
</footer>
<script src="app.js" defer></script>
</body>
</html>
"""

DISCLOSURE = """<div class="disclosure"><p><strong>Affiliate links.</strong> As an Amazon Associate I earn from qualifying
purchases, at no extra cost to you. No prices are listed here because they change; the link shows the current one on Amazon.</p></div>"""


def hero(kicker, h1, lede, actions="", badge="", art=""):
    b = '<p class="badge">%s</p>' % badge if badge else ""
    return """<section class="hero"><div class="wrap"><div class="hero-grid"><div>
%s
<p class="kicker">%s</p>
<h1>%s</h1>
<p class="lede">%s</p>
%s
</div>%s</div></div></section>""" % (b, kicker, h1, lede, actions, art)


def hero_aside(cat):
    icon = {"pregnancy": "body", "recovery": "peri", "feeding": "bottle",
            "sleep": "speaker", "onthego": "backpack"}.get(cat, "generic")
    return '<div class="hero-aside hero-aside--%s" aria-hidden="true">%s</div>' % (cat, ICONS.get(icon, ""))


def picks_section(cat, heading, note, limit="0"):
    top = ' data-top="yes"' if cat == "top" else ""
    catattr = "" if cat == "top" else ' data-cat="%s"' % cat
    lim = ' data-limit="%s"' % limit if limit != "0" else ""
    return """<section class="section"><div class="wrap">
<div class="section-head"><h2>%s</h2></div>
%s
<ul class="picks" id="product-list" data-products%s%s%s hidden></ul>
<noscript><p class="section-note">The product list needs JavaScript. You can also find these on the Mama Bump Diaries page on Facebook.</p></noscript>
</div></section>""" % (heading, DISCLOSURE, catattr, top, lim)


def prose(block, cls="prose"):
    return '<section class="section"><div class="wrap"><div class="%s">%s</div></div></section>' % (cls, block)


def skip(items):
    lis = "".join("<li><b>%s</b> %s</li>" % (t, d) for t, d in items)
    return ('<div class="skip"><h2>What we would skip</h2>'
            '<p>Not everything sold for this stage earns its place.</p><ul>%s</ul></div>' % lis)


def write(name, html):
    with io.open(name, "w", encoding="utf-8") as f:
        f.write(html)
    return name


# ---------------------------------------------------------------- home
home_art = """<div class="hero-photo"><img src="hero.jpg" alt="A mother holding her newborn against her chest in soft window light" width="1400" height="957" fetchpriority="high" decoding="async"></div>"""
HERO_PHOTO = """<div class="hero-photo"><img src="hero.jpg" alt="A mother holding her newborn against her chest in soft window light" width="1400" height="957" fetchpriority="high" decoding="async"></div>"""

home = head(
    "Mama Bump Diaries: the short list for pregnancy and new moms",
    "One short list per stage, from the third trimester to the first three months. A plain reason for every item, no prices, no paid placements.",
    "index.html",
    jsonld({"@context": "https://schema.org", "@type": "WebSite", "name": "Mama Bump Diaries",
            "inLanguage": "en-US", "url": page_url("")},
           {"@context": "https://schema.org", "@type": "Organization", "name": "Mama Bump Diaries",
            "url": page_url(""), "description": "A short gear list per stage for pregnancy, birth and the first three months."}))
home += """<section class="hero"><div class="wrap"><div class="hero-grid"><div>
<p class="badge">Twelve stages &middot; one short list</p>
<h1>The short list for the bump, the birth and <em>the blur after</em>.</h1><p class="lede">Twelve stage pages, from the third trimester to the first toys, and one plain reason for every item. No eighty-item registry, no prices that were true last Tuesday.</p>
<div class="hero-actions">
  <a class="btn" href="top-picks.html">Start with the top picks</a>
  <a class="link-quiet" href="about.html">How this list is made</a>
</div>
</div>""" + HERO_PHOTO + """</div></div></section>"""

home += picks_section("top", "Start here", "", "6")

S = ('<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.7" '
     'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">')
E = '</svg>'
ICONS = {
    "pillow": S + '<path d="M32 12a14.5 14.5 0 1 0 0 24"/><path d="M32 18a8.5 8.5 0 1 0 0 12"/>' + E,
    "body": S + '<path d="M12 34c0-10 5-16 12-16s12 6 12 16"/><path d="M11 34h26"/><path d="M24 18v-6"/><circle cx="24" cy="9" r="2.2"/>' + E,
    "peri": S + '<path d="M20 40V26h8v14z"/><path d="M24 26l6-9"/><path d="M29.5 15.5l1.5-2.5"/><path d="M18 34h12"/>' + E,
    "bottle": S + '<path d="M19 21h10v14a4 4 0 0 1-4 4h-2a4 4 0 0 1-4-4z"/><path d="M22 21v-5a2 2 0 0 1 4 0v5"/><path d="M19 26h10"/>' + E,
    "speaker": S + '<path d="M15 34V25a9 9 0 0 1 18 0v9z"/><circle cx="24" cy="26" r="3.4"/><path d="M11 34h26"/>' + E,
    "backpack": S + '<path d="M18 20h12a4 4 0 0 1 4 4v12a4 4 0 0 1-4 4H18a4 4 0 0 1-4-4V24a4 4 0 0 1 4-4z"/><path d="M21 20v-3a3 3 0 0 1 6 0v3"/><path d="M19 30h10"/>' + E,
}

tiles = [("pregnancy.html", "body", "Pregnancy", "The last trimester, and the bag you pack at the end.", "pregnancy"),
         ("recovery.html", "peri", "Recovery", "The first two weeks, which nobody quite explains.", "recovery"),
         ("feeding.html", "bottle", "Feeding", "Nursing, pumping, bottles, or all three.", "feeding"),
         ("sleep.html", "speaker", "Sleep", "Swaddles, white noise and the safe setup.", "sleep"),
         ("onthego.html", "backpack", "On the go", "The bag, the caddy, and the first trip out.", "onthego"),
         ("everything.html", "generic", "Every stage", "All twelve pages, in the order you need them.", "")]

tiles_html = "".join(
    '<li class="tile tile--%s"><a href="%s">%s<span class="tile-name">%s</span>'
    '<span class="tile-note">%s</span>%s</a></li>'
    % (c or "all", h, ICONS.get(t, ""), n, note,
       ('<span class="tile-count" data-count="%s">&nbsp;</span>' % c) if c else
       '<span class="tile-count">12 pages</span>') for h, t, n, note, c in tiles)

home += """<section class="section"><div class="wrap">
<div class="section-head"><h2>Pick your stage</h2><p>Each page is a short guide plus the few things worth buying for it.</p></div>
<ul class="tiles">%s</ul>
</div></section>""" % tiles_html

home += prose("""
<h2 style="font-size:1.42rem;margin:0 0 14px">How this list is made</h2>
<p>Every item has a reason you can read in one line: what it is for, and what to check before you buy it. If the reason is thin, the item comes off the page. When something goes out of stock for good, or a better version shows up, it gets replaced rather than added to.</p>
<p>There are no prices here. Prices move daily, and a number that is two days old is a small lie; the link takes you to the live price on Amazon. There are no star ratings either, for the same kind of reason: Amazon's program rules only allow those through their own product API.</p>
<p>Nothing on this site is a paid placement. The links are Amazon affiliate links, which means we earn a small commission if you buy, and you pay the same price either way. That is the whole business model, and it is why the list can stay short.</p>
""")

home += """<section class="section"><div class="wrap">
<div class="section-head"><h2>Start where you are</h2></div>
<div class="stages">
<a class="stage" href="pregnancy.html"><span class="stage-name">Still pregnant</span><span class="stage-when">28 to 40 weeks</span></a>
<a class="stage" href="recovery.html"><span class="stage-name">Just home from the hospital</span><span class="stage-when">First two weeks</span></a>
<a class="stage" href="sleep.html"><span class="stage-name">Awake at 3 a.m.</span><span class="stage-when">0 to 12 weeks</span></a>
<a class="stage" href="onthego.html"><span class="stage-name">Leaving the house again</span><span class="stage-when">Month one and after</span></a>
</div>
</div></section>"""
home += FOOT
write("index.html", home)


# ---------------------------------------------------------------- stage pages
def stage_page(slug, title, desc, kicker, h1, lede, cat, picks_heading, guide, skip_items, active):
    label = dict((h, t) for h, t in NAV).get(active, "")
    ld = jsonld({"@context": "https://schema.org", "@type": "CollectionPage", "name": title,
                 "description": desc, "inLanguage": "en-US", "url": page_url(active),
                 "isPartOf": {"@type": "WebSite", "name": "Mama Bump Diaries", "url": page_url("")}},
                crumb_ld(active, label), faq_ld(slug))
    html = head(title, desc, active, ld)
    html += crumbs(active, label)
    html += hero(kicker, h1, lede, art=hero_aside(cat))
    html += picks_section(cat, picks_heading, "")
    html += prose(guide)
    html += prose(skip(skip_items))
    html += faq_section(slug)
    html += keep_reading(slug)
    html += FOOT
    return write(slug, html)


def keep_reading(slug):
    others = [("pregnancy.html", "Pregnancy", "Third trimester"), ("recovery.html", "Recovery", "First two weeks"),
              ("feeding.html", "Feeding", "Nursing and bottles"), ("sleep.html", "Sleep", "0 to 12 weeks"),
              ("onthego.html", "On the go", "Month one and after"), ("top-picks.html", "Top picks", "The short list")]
    links = "".join('<a class="stage" href="%s"><span class="stage-name">%s</span>'
                    '<span class="stage-when">%s</span></a>' % (h, n, w) for h, n, w in others if h != slug)
    return """<section class="section"><div class="wrap">
<div class="section-head"><h2>Keep reading</h2></div>
<div class="stages">%s</div></div></section>""" % links


FAQS = {
    "pregnancy.html": [
        ("When should I pack my hospital bag?",
         "Around 36 weeks. Not because babies are punctual, but because the last thing you want at 2 a.m. is a list. "
         "Most people need about twelve things: ID and insurance card, a long phone cable, snacks for the person staying "
         "with you, a pillow from home, toiletries, flip flops, two going-home outfits for you, one newborn-size outfit "
         "for the baby, and a car seat already installed in the car."),
        ("Do I need a pregnancy pillow?",
         "No, but it is the one purchase in the third trimester that changes a night rather than a nursery. If you wake up "
         "on your back, or your hips ache by morning, a full-body pillow holds the position a stack of ordinary pillows "
         "loses by 3 a.m."),
        ("Do stretch mark creams actually work?",
         "No cream prevents stretch marks, and any product that promises to is selling you a feeling. A rich butter helps "
         "with the itch and the tight feeling of stretching skin, which is a good enough reason to use one. If itching gets "
         "intense, especially on your palms and soles, mention it to your OB."),
        ("What should I buy before the baby comes, and what can wait?",
         "Set up three things: a safe place to sleep, a place to change a diaper, and a way to feed. Everything else can "
         "arrive after the baby does, and most of it is easier to choose once you know what your baby is like."),
    ],
    "sleep.html": [
        ("How long should a newborn sleep at a time?",
         "Two to three hours at a stretch in the first weeks, adding up to fourteen to seventeen hours a day. Waking to "
         "feed is normal and expected at this age, and no product changes that."),
        ("When should I stop swaddling?",
         "As soon as your baby shows signs of rolling, which is usually somewhere between two and three months. At that "
         "point the arms come out, or you move to a plain sleep sack with no swaddle."),
        ("Is white noise safe for a baby?",
         "Yes, at a low volume, with the machine across the room rather than in the crib. Loud enough to cover a door "
         "closing, not loud enough to cover you talking. Keep it away from the baby's head and do not run it at full volume."),
        ("Do I need a baby monitor?",
         "No. A monitor tells you what is happening, it does not prevent anything. If you want one, buy the simple audio "
         "or video kind and put the difference into the crib and the mattress."),
    ],
    "feeding.html": [
        ("How many bottles do I need?",
         "Two, to start. Nipple preference is real and it changes, so two bottles tell you whether your baby will take "
         "that shape before you own six of the wrong one. Add more once you know."),
        ("Do I need a breast pump if I am nursing?",
         "Not a full pump on day one. A manual silicone pump catches letdown on the opposite side and takes the edge off "
         "engorgement. In the US, most insurance plans cover an electric pump, so ask before you buy one."),
        ("How do I know my baby is getting enough milk?",
         "Wet and dirty diapers, weight checks at the pediatrician, and a baby who settles after feeds. If feeds hurt "
         "through the whole feed, or your baby is not gaining, ask for a lactation consultant rather than guessing."),
        ("Is nipple cream safe for the baby?",
         "A lanolin-free one is made to be left on, with no need to wipe it off before a feed. That is the whole reason "
         "to choose it over a general-purpose balm."),
    ],
    "recovery.html": [
        ("What do hospitals send you home with after birth?",
         "A few days of supplies, not two weeks: pads, a peri bottle, mesh underwear, sometimes a sitz bath. It is enough "
         "to get home, not enough to get through the first two weeks, which is why a boxed kit is worth having at 36 weeks."),
        ("How long do you bleed after giving birth?",
         "Usually a few weeks, heavy at first and tapering off. Use pads rather than tampons. Call your doctor if you soak "
         "a pad in an hour, pass clots the size of a plum, or the bleeding gets heavier instead of lighter."),
        ("What do I need at home after a c-section?",
         "High-waist underwear that sits above the incision, a pillow to hold against your belly when you cough or laugh, "
         "and the things you use most within reach so you are not getting up and down. Your discharge papers have the rest."),
        ("When should I call the doctor after giving birth?",
         "A fever over 100.4 F, bleeding that soaks a pad in an hour, a headache that will not shift, pain or swelling in "
         "one calf, a wound that looks infected, or thoughts that frighten you. Nobody on that line is annoyed by the call."),
    ],
    "onthego.html": [
        ("What should I keep in my diaper bag?",
         "One diaper for every two to three hours out plus two spares, a pack of wipes, one full change of clothes for the "
         "baby, a bag for dirty things, a burp cloth, a bottle if you are bottle feeding, and water for you."),
        ("How many diapers do I need for a day out?",
         "One for every two to three hours, plus two spares. Newborns go through eight to twelve a day, and a spare in the "
         "car has saved more than one outing."),
        ("Do I need a special diaper bag?",
         "No. You need a bag that opens wide enough to see the bottom and leaves your hands free, so a backpack works. "
         "Stroller clips and a changing pad help more than extra pockets."),
        ("When can I take a newborn outside?",
         "You can go outside right away; fresh air is not the problem. Keep a newborn away from crowds and anyone who is "
         "sick, and ask your pediatrician if you are unsure about a particular trip."),
    ],
}


stage_page(
    "pregnancy.html",
    "Third Trimester Gear That Actually Helps | Mama Bump Diaries",
    "What is worth buying in the last weeks of pregnancy: sleep support, belly care, and the hospital bag you pack at 36 weeks.",
    "Stage one &middot; 28 to 40 weeks",
    "The third trimester, and the bag you pack at the end of it.",
    "Your body has opinions about sleep now, and the list of things that genuinely help is shorter than the internet says. <span data-rendered-count-for='product-list' data-count-singular='One product earns a place here.' data-count-plural='{count} products earn a place here.' data-count-zero='No products earn a place here yet.'>A short list earns a place here.</span> The notes below matter more than a long list.",
    "pregnancy", "What may help",
    """
<h2>What to know in the last stretch</h2>
<h3>Side sleeping is the project</h3>
<p>From about 20 weeks your doctor will keep telling you to sleep on your side, usually the left. The honest problem is not motivation, it is that a stack of ordinary pillows slides apart by 3 a.m. and you wake up on your back again. A full-body pillow is the one purchase in this stage that changes a night rather than a nursery.</p>
<h3>Itching is normal. Itching everywhere is worth a call</h3>
<p>Skin stretches, and stretched skin itches. A rich butter helps with the itch and the tight feeling, and that is a good enough reason to buy one. What no cream does is prevent stretch marks, and anything promising that is selling you a feeling. If the itch gets intense, especially on your palms and soles, or comes with a rash, put it on the list for your next OB appointment rather than buying a stronger cream.</p>
<h3>Pack the bag at 36 weeks</h3>
<p>Not because babies are punctual, but because you will not want to be thinking about it at 2 a.m. The things people forget: a charger with a long cable, snacks for the person staying with you, a pillow from home, and a going-home outfit sized for a newborn rather than a doll.</p>
<h3>Buy the recovery kit now, not after</h3>
<p>It is the one order that is genuinely awkward to place from a hospital bed. The <a href="recovery.html">recovery page</a> covers what goes in it and what the hospital already gives you.</p>
""",
    [("Anything that promises no stretch marks.", "Cocoa butter, oils, and forty-dollar creams feel lovely. They do not change what your skin does."),
     ("Maternity clothes bought in month five.", "Your ribs and hips keep changing. Buy two things that fit this week and wait."),
     ("A hospital bag kit with forty pieces.", "You need about twelve things, and the hospital supplies half of them.")],
    "pregnancy.html")

stage_page(
    "sleep.html",
    "Newborn Sleep Gear and Safe Sleep Basics | Mama Bump Diaries",
    "Swaddles, white noise and the safe sleep setup for the first twelve weeks, plus the sleep products worth leaving on the shelf.",
    "Stage two &middot; 0 to 12 weeks",
    "Newborn sleep: what helps, and what to leave on the shelf.",
    "Newborns wake every two or three hours, and no product changes that. What gear can do is make the safe version of sleep easy enough that you actually do it at 3 a.m.",
    "sleep", "The sleep picks",
    """
<h2>What to know in the first twelve weeks</h2>
<h3>The safe setup, in one line</h3>
<p>On the back, on a firm flat surface, in their own sleep space in your room, with nothing loose. That line covers most of what the American Academy of Pediatrics recommends for the first year, and it rules out a surprising amount of what is for sale in the baby aisle.</p>
<h3>Swaddles are temporary, and that is fine</h3>
<p>A swaddle helps with the startle reflex in the first weeks, which is most of what people mean when they say their baby sleeps better swaddled. Stop swaddling with the arms in as soon as your baby starts showing signs of rolling, usually somewhere around two to three months, and move to arms out or a plain sleep sack. A three-way swaddle is the one that survives that change instead of being replaced by it.</p>
<h3>White noise: steady, low, and not loud</h3>
<p>A continuous sound at a low volume, with the machine across the room rather than in the crib. Loud enough to cover a door closing, not loud enough to cover you talking. Machines that also run a dim night light and a time-to-rise clock are the ones still in use at two years old, which is a better way to judge the price than the newborn specs.</p>
<h3>The monitor is not what keeps a baby safe</h3>
<p>No monitor prevents anything. It tells you what is already happening. Buy the boring one and put the difference into the crib and the mattress.</p>
<h3>Nobody needs a nursery finished before the baby arrives</h3>
<p>For the first months the baby is in your room, and the nursery is a changing table and a place to put gifts. Set up the sleep space and the changing space, and leave the rest for when you know what you actually use.</p>
""",
    [("Weighted sleep sacks and weighted swaddles.", "The AAP advises against weighted sleep products for babies. Skip the whole category, not just the cheap ones."),
     ("Crib bumpers, pillows and positioners.", "All of it is a suffocation risk, and none of it belongs in a crib."),
     ("Inclined sleepers and loungers used for overnight sleep.", "A lounger is not a sleep surface. Flat and firm, every time.")],
    "sleep.html")

stage_page(
    "feeding.html",
    "Nursing and Bottle Gear for New Moms | Mama Bump Diaries",
    "Nursing pillows, a manual pump, first bottles and nipple care, plus what to skip before you know what your baby takes.",
    "Stage two &middot; 0 to 12 weeks",
    "Feeding, however it happens.",
    "Nursing, pumping, formula, or all three in the same week. The gear is not the hard part of feeding, but the wrong gear makes a hard week harder.",
    "feeding", "The feeding picks",
    """
<h2>What to know in the first month</h2>
<h3>The first two weeks are a skill problem, not a gear problem</h3>
<p>Latch takes practice, and almost everyone needs hands-on help in the beginning. In the US, hospitals have lactation consultants, most insurance plans cover outpatient visits, and WIC does too. Ask before you are discharged, and ask again at the two-week check if it still hurts. A pillow makes the position easier; it does not fix a latch.</p>
<h3>The one pump worth having even if you mostly nurse</h3>
<p>A manual silicone pump on the opposite side during a feed collects the letdown that would otherwise end up in a nursing pad. It is also the cheapest way to build a small stash without committing to a full pump, and it is the thing people reach for at 5 a.m. when one side is engorged and the baby is not hungry.</p>
<h3>Buy two bottles, not eight</h3>
<p>Nipple preference is real, and it changes. Two bottles of one shape tell you whether your baby will take it, and whether you like washing it, before you buy six of the wrong one. If you are combination feeding, paced feeding keeps the bottle from becoming the easier option by accident.</p>
<h3>Nipple care, and when pain means something else</h3>
<p>A butter helps with dryness and the sensitivity of the first weeks, and a lanolin-free one saves you wiping it off before every feed. Pain that lasts through the whole feed, cracking or bleeding usually means the latch needs adjusting rather than more cream. Get it looked at early; it is much easier to fix in week one than week five.</p>
""",
    [("Eight-bottle sets with a warmer and a sterilizer.", "You do not know the nipple yet, and a dishwasher handles sterilizing."),
     ("Supply supplements before you have seen a lactation consultant.", "Most low supply is a frequency or latch problem, and a capsule does not fix either."),
     ("Nursing covers for the first month.", "You will mostly be at home. They are easy to buy later, and easier to choose once you know what you like.")],
    "feeding.html")

stage_page(
    "recovery.html",
    "Postpartum Recovery: What to Have Ready | Mama Bump Diaries",
    "What to have at home for postpartum recovery: the hospital sends you home with days of supplies, not two weeks. Plus the symptoms to call about.",
    "Stage three &middot; the first two weeks",
    "The first two weeks are their own thing.",
    "After the birth, you go home with supplies and instructions to rest. <span data-rendered-count-for='product-list' data-count-singular='One product is worth having before you go in.' data-count-plural='{count} products are worth having before you go in.' data-count-zero='No products are listed for this stage yet.'>A short list is worth having before you go in.</span>",
    "recovery", "The recovery picks",
    """
<h2>What to know when you get home</h2>
<h3>The hospital starts the kit, you finish it</h3>
<p>Hospitals send you home with a few days of supplies, not two weeks. A boxed recovery kit covers the gap: ice pads for the first days, witch hazel liners for after that, and a peri bottle for every bathroom trip. Order it around 36 weeks so it is already in the house when you walk back in with a newborn.</p>
<h3>The peri bottle is the whole trick</h3>
<p>Warm water, front to back, then pat dry instead of wiping. It is the single thing that makes the first week's bathroom trips bearable. The upside-down bottles reach at an angle the hospital one does not, which is a small detail you will appreciate twice a day.</p>
<h3>A c-section changes which underwear you want</h3>
<p>After a c-section, anything that sits on the waistband line hurts, and high-waist disposable underwear sits above the incision instead. After a vaginal birth the same thing works for a different reason: it holds a pad where it needs to be, and you can throw it away. Buy both sizes if you are not sure; you will not be measuring yourself in week one.</p>
<h3>The list you actually call about</h3>
<p>Your discharge papers have a list of warning signs, and it is worth reading once while you are still in the hospital. The ones people wait too long on: bleeding that soaks a pad in an hour, a fever over 100.4&deg;F, a headache that will not shift, pain or swelling in one calf, and any thoughts that frighten you. Call. Nobody on that line is annoyed by the call.</p>
<h3>Rest is the treatment</h3>
<p>Six weeks is not a fitness timeline, it is a healing one. Visitors can wait, the laundry can wait, and the only thing on the schedule is feeding the baby and feeding yourself.</p>
""",
    [("Waist trainers and girdles sold as recovery.", "Compression is not healing. Ask your OB before anything that squeezes."),
     ("Detox teas and snap-back programs.", "The first six weeks are for healing. Nothing you drink speeds up a uterus."),
     ("A second peri bottle.", "One comes home from the hospital, and the kit has the better one.")],
    "recovery.html")

stage_page(
    "onthego.html",
    "Diaper Bag and Changing Station Setup | Mama Bump Diaries",
    "What actually goes in the diaper bag, a changing caddy that moves with you, and the gear worth skipping for the first trip out.",
    "Stage four &middot; month one and after",
    "Leaving the house with a newborn.",
    "The first trip out is mostly a packing problem. It gets easier once the bag and the changing station stop being improvised every time.",
    "onthego", "The on-the-go picks",
    """
<h2>What to know before the first trip out</h2>
<h3>What actually goes in the bag</h3>
<p>One diaper for every two to three hours out, plus two spares. A pack of wipes. One full change of clothes for the baby, in a bag you do not mind putting dirty things back into. A burp cloth. A bottle if you are bottle feeding, with the milk kept cold until you need it. Water and a snack for you, because the baby is not the one who gets dizzy.</p>
<h3>The changing station that moves</h3>
<p>A caddy with diapers, wipes and cream lives in whichever room you are in, and a second one in the car turns the trunk into a changing table. It sounds like a small thing until the first 2 a.m. trip back downstairs with a baby who has just been changed and is not finished.</p>
<h3>Backpack over shoulder bag</h3>
<p>You will be carrying a baby in one arm. Two shoulder straps and stroller clips leave both hands free, and a bag that opens wide enough to see the bottom is the difference between finding the spare onesie and unpacking everything in a parking lot.</p>
<h3>Two bags, not four</h3>
<p>One bag you actually use, and one spare set of clothes that lives in the car. Every other bag becomes a bag you empty out in six months and wonder about.</p>
""",
    [("Forty-piece diaper bag kits.", "Mostly filler. The wipes case is the only part anyone keeps."),
     ("Wipe warmers.", "Another thing to clean, and they dry the wipes out."),
     ("A second diaper bag for quick trips.", "One bag, packed and ready, is faster than two half-packed ones.")],
    "onthego.html")

# ---------------------------------------------------------------- top picks
ld = jsonld({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Top picks",
             "inLanguage": "en-US", "url": page_url("top-picks.html"),
             "isPartOf": {"@type": "WebSite", "name": "Mama Bump Diaries", "url": page_url("")}},
            crumb_ld("top-picks.html", "Top picks"))
tp = head("Top Picks: The Short List | Mama Bump Diaries",
          "The short list of products we would put in front of a friend first, from the whole Mama Bump Diaries list.",
          "top-picks.html", ld)
tp += crumbs("top-picks.html", "Top picks")
tp += hero("The short list", "Top picks, in one place.",
           "If you only read one page, start here. <span data-rendered-count-for='product-list' data-count-singular='One top pick is listed below.' data-count-plural='{count} top picks are listed below.' data-count-zero='No products are marked as top picks yet.'>A short list is below.</span> The products are in the order we would buy them.")
tp += picks_section("top", "Top picks", "")
tp += prose("""
<h2 style="font-size:1.42rem;margin:0 0 14px">How to read this list</h2>
<p>These are not the most popular items on Amazon, they are the ones we would hand to a friend with a due date. Each stage page has the longer reasoning and the things we would leave on the shelf, which is often the more useful half.</p>
<p>If you are still pregnant, start with the <a href="pregnancy.html">third trimester page</a>. If you are already home, the <a href="recovery.html">first two weeks</a> is the one that matters today.</p>
""")
tp += keep_reading("top-picks.html")
tp += FOOT
write("top-picks.html", tp)

# ---------------------------------------------------------------- about
ab = head("About Mama Bump Diaries: how this list is made",
          "Why the list is short, how a product earns a place on it, what this site does not show, and who writes it.",
          "about.html", jsonld({"@context": "https://schema.org", "@type": "AboutPage",
                                "name": "About Mama Bump Diaries", "inLanguage": "en-US",
                                "url": page_url("about.html")},
                               crumb_ld("about.html", "About")))
ab += crumbs("about.html", "About")
ab += hero("About", "Why this list is short.",
           "Mama Bump Diaries started as a page for expecting moms. This site is the list behind it: one page per stage, a handful of items on each, and a plain reason for every one.")
ab += prose("""
<h2>How a product gets here</h2>
<p>It has to solve something that actually comes up in the first three months, and it has to be describable in two sentences without marketing language. If the reason is thin, it does not go on the page. Products come off the list when they go out of stock for good, or when a better version replaces them. The list is short on purpose: a page of forty items is a page nobody reads.</p>
<h2>What we do not do</h2>
<ul>
<li><b>No prices.</b> Prices move daily, and a number that is two days old is a small lie. The link goes to the live price on Amazon.</li>
<li><b>No star ratings.</b> Amazon's program rules only allow review and rating content through their own product API, so we do not display it at all.</li>
<li><b>No paid placements.</b> No brand pays to be on this list, and there are no sponsored posts or gifted placements.</li>
<li><b>No Amazon logos.</b> Product photos come from Amazon's image server, unaltered and linked to their product pages, which is what the Associates license allows.</li>
</ul>
<h2>How it is paid for</h2>
<p>The product links are Amazon affiliate links. If you buy through one, Amazon pays a small commission and you pay exactly the same price. That is the whole business model, and it is why there is no advertising on the page competing with the advice.</p>
<h2>Who writes it</h2>
<p>The person behind the Mama Bump Diaries page. Not a doctor, not a lactation consultant, not a pediatric nurse. Where a question is medical, the page says ask yours, because that is the only answer that is actually about your baby.</p>
<h2>Corrections</h2>
<p>If something here is wrong, out of date, or has been discontinued, tell us on the Mama Bump Diaries page on Facebook and it gets fixed. A gear list that nobody maintains is worse than no list.</p>
""")
ab += FOOT
write("about.html", ab)

# ---------------------------------------------------------------- disclosure
di = head("Affiliate Disclosure and Privacy | Mama Bump Diaries",
          "How Mama Bump Diaries earns money, what it does not display, and what data this site does and does not collect.",
          "disclosure.html", jsonld({"@context": "https://schema.org", "@type": "WebPage",
                                     "name": "Affiliate disclosure and privacy", "inLanguage": "en-US",
                                     "url": page_url("disclosure.html")},
                                    crumb_ld("disclosure.html", "Disclosure")))
di += crumbs("disclosure.html", "Disclosure")
di += hero("The fine print", "Affiliate disclosure and privacy.",
           "Short version: the links pay us a small commission, the price you pay does not change, and this site collects nothing about you.")
di += prose("""
<h2>Affiliate disclosure</h2>
<p>Mama Bump Diaries is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com.</p>
<p><b>As an Amazon Associate I earn from qualifying purchases.</b></p>
<p>When you click a product link on this site and buy something, Amazon pays us a small commission. You pay the same price you would have paid without the link. No brand pays for a place on the list, and nothing here is a sponsored post.</p>
<h2>What this site does not display</h2>
<p>No prices. Amazon's program rules only allow price and availability data through their own product API, and prices change constantly anyway, so every product link sends you to Amazon for the current price.</p>
<p>No star ratings or customer reviews, for the same reason: those also have to come from Amazon's API to be displayed, so they are not displayed at all.</p>
<p>No Amazon logos. The product photos come from Amazon's own image servers and are used the way the Associates license allows: unaltered, and each one links to its product page. The line drawings are ours.</p>
<h2>Privacy</h2>
<p>This site is a set of static pages. It sets no cookies, runs no analytics, no advertising scripts and no tracking pixels. There is no email list, no account, no comment section, and no form that collects anything.</p>
<p>The pages are hosted on GitHub Pages, which keeps standard web server logs (such as IP address and browser type) for security and reliability, under GitHub's own privacy statement.</p>
<p>When you click a product link you leave this site and go to Amazon, and Amazon's privacy notice applies from that point, including the cookies it uses to attribute a purchase to an affiliate link.</p>
<h2>Photography</h2>
<p>The photograph at the top of the home page is by Laura Garcia on Pexels. The Pexels license allows free commercial use and does not require attribution; we credit it anyway. Product photographs are served from Amazon's own image servers, unaltered, and each one links to its product page.</p>
<h2>Contact</h2>
<p>Questions, corrections or a product you think belongs on the list: message the Mama Bump Diaries page on Facebook.</p>
""")
di += FOOT
write("disclosure.html", di)

# ---------------------------------------------------------------- 404
nf = head("Page not found | Mama Bump Diaries", "That page is not here.", "", noindex=True)
nf += """<section class="center-page"><div class="wrap">
<p class="kicker">404</p>
<h1>That page has moved, or never existed.</h1>
<p>The list is still where it was. Try one of the stage pages, or start from the top picks.</p>
<p><a class="btn" href="index.html">Back to the list</a></p>
</div></section>"""
nf += FOOT
write("404.html", nf)

# ---------------------------------------------------------------- robots + sitemap
pages = ["", "pregnancy.html", "recovery.html", "feeding.html", "sleep.html", "onthego.html",
         "top-picks.html", "about.html", "disclosure.html"]
robots = "User-agent: *\nAllow: /\n"
if SITE:
    robots += "\nSitemap: %s/sitemap.xml\n" % SITE
write("robots.txt", robots)

sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<!-- Generated by build.py for %s. Re-run with SITE_URL=https://your-address/ to change the address. -->' % SITE,
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in pages:
    sm.append("  <url><loc>%s/%s</loc><changefreq>weekly</changefreq><priority>%s</priority></url>"
              % (TOKEN, p, "1.0" if p == "" else "0.8"))
sm.append("</urlset>\n")
write("sitemap.xml", "\n".join(sm))

print("built:", sorted(os.listdir(".")))


# =====================================================================
# Expansion pass: hospital bag, bottles, bath, play, travel, lactation,
# gestational diabetes, plus the all-stages page and full sitemap.
# =====================================================================

FAQS.update({
    "hospital.html": [
        ("When should I pack my hospital bag?",
         "At 36 weeks. A bag packed early is a bag someone else can carry to the car for you, and it means the last thing you are doing before you leave is not looking for a phone cable."),
        ("What does the hospital actually give you?",
         "Pads, a peri bottle, mesh underwear, ice packs, and formula or a pump if you need one. Ask for extras before you are discharged; you have already paid for them."),
        ("Do I need my own pillow?",
         "A pillow from home helps more than most of what people pack, because hospital pillows are plastic-covered and thin. Bring a case you would not mind losing."),
        ("What should I wear home?",
         "Whatever fit you at about six months pregnant. Nobody returns to their pre-pregnancy jeans in three days, and the ride home is not a photo shoot."),
    ],
    "bottles.html": [
        ("How many bottles do I need to start?",
         "Two. Nipple preference is real, and two bottles of one shape tell you whether your baby takes it before you have a shelf of the wrong one."),
        ("Do I have to sterilize bottles every time?",
         "For a healthy newborn, most US pediatricians say daily sterilizing plus a hot soapy wash after each feed. A dishwasher on a hot cycle counts. Ask your pediatrician for your baby."),
        ("What is nursery water for?",
         "It is purified water sold for mixing powdered formula. Whether your family needs a specific water is a question for your pediatrician, since it depends on your tap water and your baby."),
        ("Dr. Brown's or Philips Avent?",
         "Dr. Brown's has an internal vent that comes apart into five pieces and is the one parents of colicky babies reach for. Avent has fewer parts and a wider nipple. Both are on this page for that reason."),
    ],
    "bath.html": [
        ("How often does a newborn need a bath?",
         "Two or three times a week is plenty. Newborns do not get dirty, and daily baths dry out skin. Sponge baths until the cord stump falls off."),
        ("What temperature should the water be?",
         "Around 100 F, or whatever feels warm but not hot on the inside of your wrist. A thermometer is optional; your elbow works."),
        ("Ointment or cream for diaper rash?",
         "An ointment, meaning petrolatum-based, stays where you put it. A cream soaks in. For prevention, the thick one wins."),
        ("Do I need a baby bath thermometer?",
         "No, but if you are anxious in the first weeks it is a cheap way to stop second-guessing yourself. Your elbow is the free version."),
    ],
    "play.html": [
        ("What can a newborn actually see?",
         "About 8 to 12 inches, in high contrast. Black and white patterns hold attention longer than pastel colors in the first two months."),
        ("When does a play gym get used?",
         "Around six to eight weeks, when batting at things starts. Before that the baby is on their back looking at you, which is the actual toy."),
        ("How much tummy time and when?",
         "A few minutes at a time, several times a day, starting from the first days, always awake and supervised. It is hard work for a newborn and short sessions count."),
        ("Do I need a toy subscription?",
         "No. A play gym, a few high-contrast things and your face cover the first four months. Subscriptions start earning their place when the baby starts reaching for new textures."),
    ],
    "travel.html": [
        ("Which comes first, the car seat or the stroller?",
         "The car seat. It has to fit your car and your baby, and it is the item with a legal requirement attached. The stroller is chosen around it, or bought as a travel system with it."),
        ("What is a travel system?",
         "A car seat that clicks into a stroller frame. You buy them together, or buy a frame that takes the seat you already have. It saves transferring a sleeping baby."),
        ("Do I need a full-size stroller for a newborn?",
         "A newborn needs to lie flat or near flat, so a stroller with a bassinet mode or a reclining seat. An umbrella stroller is for later, or for short trips."),
        ("How much should a stroller weigh?",
         "Light enough that you can lift it into the trunk with one hand while holding the baby. For most people that means under about 18 lbs, and lighter if you take buses or stairs."),
    ],
    "lactation.html": [
        ("Do lactation teas and cookies actually increase milk supply?",
         "That is a question for a lactation consultant or your doctor, not for a product page. Supply is mostly about how often milk is removed. What is on this page is what the products are and how mothers use them."),
        ("Is fenugreek safe while breastfeeding?",
         "Ask your doctor before taking it, especially if you are on medication for diabetes or thyroid conditions. Herbal does not mean no interactions."),
        ("How much water should I drink while nursing?",
         "Enough that you are not thirsty, and more than you think. An electrolyte drink is one way to keep drinking when you are feeding around the clock; it is not a supply product."),
        ("Are lactation supplements regulated?",
         "In the US they are sold as dietary supplements, which means they are not reviewed by the FDA for effectiveness before sale. Your lactation consultant or OB is the person to ask."),
    ],
    "gd.html": [
        ("Do test strips work with any meter?",
         "No. Strips are made for one meter family. A kit that includes the meter and 100 strips is the cheapest way to start, and after that you buy the strips that match."),
        ("How often will I need to test?",
         "Usually four times a day: fasting, then after each meal. Your care team sets the schedule and the targets, and they vary by practice."),
        ("Do I need a written log?",
         "Many clinics still ask for one at each appointment, and a paper log is easier to hand over than scrolling a phone. Keep it in the bag with the meter."),
        ("Can I use a continuous glucose monitor instead?",
         "Only if your care team recommends it. Do not buy one on your own; the readings need interpreting and the cost is not trivial."),
    ],
})

ALL_PAGES = [("pregnancy.html", "Pregnancy", "28 to 40 weeks"),
             ("hospital.html", "Hospital bag", "Pack at 36 weeks"),
             ("recovery.html", "Recovery", "First two weeks"),
             ("feeding.html", "Feeding", "Nursing and pumping"),
             ("bottles.html", "Bottles", "Washing and water"),
             ("lactation.html", "Lactation", "Teas, cookies, drinks"),
             ("sleep.html", "Sleep", "0 to 12 weeks"),
             ("bath.html", "Bath and skin", "0 to 6 months"),
             ("play.html", "Play", "First toys"),
             ("travel.html", "Travel", "Strollers and seats"),
             ("onthego.html", "On the go", "Bags and changing"),
             ("gd.html", "Gestational diabetes", "Testing at home")]


def keep_reading(slug):
    links = "".join('<a class="stage" href="%s"><span class="stage-name">%s</span>'
                    '<span class="stage-when">%s</span></a>' % (h, n, w)
                    for h, n, w in ALL_PAGES + [("top-picks.html", "Top picks", "The short list")]
                    if h != slug)
    return """<section class="section"><div class="wrap">
<div class="section-head"><h2>Keep reading</h2></div>
<div class="stages">%s</div></div></section>""" % links


stage_page(
    "hospital.html",
    "Hospital Bag Checklist: What to Pack | Mama Bump Diaries",
    "What goes in the bag at 36 weeks, what the hospital already supplies, and the three things you will actually wear.",
    "Stage two &middot; pack at 36 weeks",
    "The bag you pack at 36 weeks.",
    "Hospitals supply more than people expect and less than you need. This is the short version: three things to wear, one bag, and a list of what to leave at home.",
    "hospital", "What goes in the bag",
    """
<h2>What to know before you pack</h2>
<h3>A bag packed at 36 weeks is a bag someone else can carry</h3>
<p>The point of packing early is not that babies are punctual. It is that at 2 a.m. you should be able to point at a bag and get in the car. Two nightgowns, one robe, one going-home outfit, toiletries, a long phone cable, snacks for the person staying with you, and a pillow from home in a case you would not mind losing.</p>
<h3>Your own nightgown beats the hospital one</h3>
<p>Labor and the first night involve checks, monitors and ice packs. A nightgown that opens at the front and does not need untying at the shoulder is easier than it sounds, and having your own means you are not holding a thin cotton gown closed on the way down a corridor.</p>
<h3>Two nursing bras, not five</h3>
<p>Band sizes move in the first week, sometimes twice. Buy two seamless ones in the size you are now, then buy the rest once your milk has come in and settled. Anything bought at 36 weeks is a guess about a body you have not met yet.</p>
<h3>Take the supplies home</h3>
<p>Pads, a peri bottle, mesh underwear, ice packs, and formula or a pump if you need one. Ask for extras before discharge. You have paid for them, and the alternative is a pharmacy run in week one.</p>
<h3>What to leave at home</h3>
<p>Your whole skincare routine, three books, and anything you would be sad to lose. You will use about a fifth of what you pack, and the rest is a bag you carry twice and unpack a week later.</p>
""",
    [("A forty-piece hospital bag kit.", "Half of it duplicates what the hospital hands you on the first night."),
     ("Bulk maternity pads before you know what you like.", "Start with the hospital's, then order the ones you actually reach for."),
     ("Expensive nursing bras in month eight.", "Your band size will change before you wear them properly.")],
    "hospital.html")

stage_page(
    "bottles.html",
    "Bottles, Sterilizing and Nursery Water | Mama Bump Diaries",
    "The two bottles worth starting with, the washing and drying that comes with them, and what nursery water is for.",
    "Stage three &middot; bottles and washing",
    "Bottles, and everything that comes with them.",
    "Two bottles tell you whether your baby takes a shape. Everything after that is washing, drying, and, if you use powdered formula, water.",
    "bottles", "The bottle shelf",
    """
<h2>What to know before you buy a set</h2>
<h3>The two bottles everyone compares are doing different jobs</h3>
<p>Dr. Brown's has an internal vent that comes apart into five pieces, and it is what parents of colicky babies tend to reach for. Philips Avent has a wider, breast-shaped nipple and fewer parts to wash. Neither is better in general; the difference is whether you want to solve for gas or for washing up.</p>
<h3>The washing is the real cost</h3>
<p>Four bottles a day means four bottles washed, every day, for months. A brush set with a valve brush is not a luxury if your bottles have valves. A sterilizer that also dries means the bottles go back in the cabinet instead of sitting wet on a rack overnight.</p>
<h3>Sterilizing, briefly</h3>
<p>For a healthy newborn most US pediatricians say daily sterilizing plus a hot soapy wash after each feed, and a dishwasher on a hot cycle counts. Ask yours for your baby; premature babies and some medical conditions get different advice.</p>
<h3>Nursery water is water</h3>
<p>It is purified water sold for mixing powdered formula. Whether your family needs a specific water depends on your tap water and your baby, which makes it a question for your pediatrician rather than a product page. What the bottle is: purified, and sold in a gallon so you are not buying small bottles every week.</p>
""",
    [("Eight-bottle sets with a warmer and a sterilizer included.", "You do not know the nipple yet, and the dishwasher already sterilizes."),
     ("A bottle warmer.", "Most babies take a bottle at room temperature, and a jug of warm water does the same job."),
     ("Specialty formula water before you have asked your pediatrician.", "Tap water is fine in most US homes; the exception is a question for them.")],
    "bottles.html")

stage_page(
    "bath.html",
    "Baby Bath and Skin Care for Newborns | Mama Bump Diaries",
    "How often to bathe a newborn, what to use on their skin, and a short list of products worth the shelf space.",
    "Stage three &middot; bath and skin",
    "Bath time, minus the production.",
    "Newborn bath and skin care can stay simple. <span data-rendered-count-for='product-list' data-count-singular='One product is worth the shelf space.' data-count-plural='{count} products are worth the shelf space.' data-count-zero='No products are listed for this stage yet.'>A short list is worth the shelf space.</span>",
    "bath", "The bath shelf",
    """
<h2>What to know in the first months</h2>
<h3>Sponge baths until the cord stump falls off</h3>
<p>No immersion until the stump is gone, which is usually one to three weeks. After that, two or three baths a week is plenty. Daily baths are a habit from somewhere else, and they dry out newborn skin.</p>
<h3>The tub has to grow, or you buy twice</h3>
<p>A tub with a newborn sling and a toddler seat covers about eighteen months. The sling does the work at the start: it holds a slippery baby at an angle while both your hands are busy, and it comes out when the baby can sit.</p>
<h3>One wash, not four</h3>
<p>A 2-in-1 wash and shampoo means one bottle at the side of the tub instead of a row of them. Oat-based ones are the usual first choice for newborn skin. If your baby has eczema, your pediatrician's advice beats anything on this page.</p>
<h3>Ointment is not cream</h3>
<p>For the diaper line, a petrolatum-based ointment stays where you put it and forms a barrier. A cream soaks in and disappears. For prevention, the thick one wins; for a rash that is already angry, ask your pediatrician.</p>
""",
    [("Bath toys.", "A newborn does not play in the bath. Buy them when the baby can sit up and ask for them."),
     ("Hooded towels in four designs.", "Two is enough, and a normal towel works."),
     ("A bath thermometer.", "Your elbow is the free version. If you are anxious in week one, it is a cheap way to stop second-guessing.")],
    "bath.html")

stage_page(
    "play.html",
    "First Toys: What a Newborn Actually Uses | Mama Bump Diaries",
    "High-contrast cards, a play gym, and the truth about what a newborn can see in the first three months.",
    "Stage three &middot; play",
    "The first toys are mostly for you.",
    "A newborn sees about 8 to 12 inches, in high contrast, and spends most of the day looking at a face. The gear that earns its space is small and boring.",
    "play", "The first toys",
    """
<h2>What to know about play in the first months</h2>
<h3>Eight to twelve inches, black and white</h3>
<p>That is the range a newborn focuses at, and high-contrast patterns hold attention longer than pastel colors until about two months. Cards you hold up at feeding distance do more than a shelf of toys with lights.</p>
<h3>A play gym starts paying at six to eight weeks</h3>
<p>Before that the baby is on their back looking at you, which is the actual entertainment. Once batting starts, an overhead gym with a wooden frame and no batteries gives them a simple place to reach for toys.</p>
<h3>Tummy time is the real workout</h3>
<p>A few minutes at a time, several times a day, from the first weeks, always awake and supervised. Short sessions count. A mirror or a high-contrast card on the floor in front of them is enough to make it last longer.</p>
<h3>Batteries are not the point</h3>
<p>A toy that does the playing for the baby gets watched, not used. The things that get picked up again are the ones that respond to what the baby does, which at this age means crinkle, weight and contrast.</p>
""",
    [("A toy subscription before four months.", "It starts earning its place when the baby reaches for new textures, not before."),
     ("Light-up, sound-everything toys.", "They get watched, not used, and you will hear them in your sleep."),
     ("A crib mobile with a motor.", "It is on for two minutes and then it is a decoration you have to dust.")],
    "play.html")

stage_page(
    "travel.html",
    "Strollers and Car Seats: How to Choose | Mama Bump Diaries",
    "Start with the car seat, then pick a full-size stroller, a lightweight one, or a travel system. The decision order matters more than the brand.",
    "Stage four &middot; strollers and seats",
    "The stroller decision, and the car seat that goes with it.",
    "This is the biggest single purchase on the site and the one where the wrong pick costs the most. The order you decide in saves more money than the brand you land on.",
    "travel", "The travel picks",
    """
<h2>How to decide, in order</h2>
<h3>Car seat first, always</h3>
<p>The seat has to fit your car, your back seat and your baby, and it is the item with a legal requirement attached. Infant seats are rated by weight, and the light ones are worth the money because you lift them in and out of a car ten times a day for a year.</p>
<h3>Then decide which stroller shape you are</h3>
<p>There are three, and they are not interchangeable. A full-size stroller with a reversible seat is for daily walks and a trunk that fits it. A lightweight stroller with a compact fold is for the car, the bus and the trip to grandma's. A travel system is a car seat that becomes the stroller, and you give up the basket to get it.</p>
<h3>The travel system question</h3>
<p>If you are in and out of a car all day, a seat that clicks into wheels saves you transferring a sleeping baby several times a day. If you walk more than you drive, a full-size stroller with a lie-flat seat is better value, and you buy a separate car seat for the car.</p>
<h3>What to check before you pay</h3>
<p>Can you lift it into the trunk with one hand while holding the baby? Does it fit through your front door and the aisle of the store you actually use? Does the seat lie flat enough for a newborn? Those three questions eliminate most of the market.</p>
""",
    [("A second stroller in month one.", "Use the one you have for a month before deciding what the second should be."),
     ("A bassinet attachment if you mostly drive.", "It is lovely on paper and lives in the hall."),
     ("A stroller you cannot lift alone.", "If it takes two hands and a hip, it will stay in the car.")],
    "travel.html")

stage_page(
    "lactation.html",
    "Lactation Teas, Cookies and Drinks | Mama Bump Diaries",
    "What is in lactation teas, cookies and electrolyte drinks, what mothers use them for, and why this page makes no claim about supply.",
    "Stage three &middot; lactation shelf",
    "The things sold for milk supply.",
    "Teas, cookies and electrolyte drinks. This page says what is in them and what mothers use them for. It does not say they work, because that is a question for a lactation consultant or your doctor.",
    "lactation", "The lactation shelf",
    """
<h2>Read this before the list</h2>
<h3>What this page is not</h3>
<p>Nothing here is medical advice, and nothing here is a claim about your milk supply. Supply is mostly about how often and how well milk is removed, which is a latch and frequency question. If you are worried about supply, a lactation consultant or your OB is the person to ask, and most US insurance plans cover the visit.</p>
<h3>The tea</h3>
<p>A blend of fennel, fenugreek and blessed thistle, brewed like any herbal tea, sold in boxes of 96 bags. Mothers drink it warm, several cups a day, mostly in the first weeks. If you are on medication for diabetes or a thyroid condition, ask your doctor before you start on fenugreek.</p>
<h3>The cookies are a snack</h3>
<p>Oat, flax and brewer's yeast in a cookie bite. In month one, eating anything at 3 a.m. is a win, and these are sold in packs you can keep in a bag. Treat them as food, not as a treatment.</p>
<h3>The drinks are hydration</h3>
<p>An electrolyte powder with no sugar, in single-serve packets. Nursing makes you thirsty, and drinking enough is the boring part of the first month. It is a hydration drink; it is not a supply product, and no packet is going to change your output.</p>
<h3>On supplements</h3>
<p>In the US, lactation supplements are sold as dietary supplements, which means they are not reviewed by the FDA for effectiveness before sale. That is not a reason to avoid all of them; it is a reason to ask your lactation consultant or OB rather than a label.</p>
""",
    [("Anything promising a number.", "A packet that claims a percentage increase in supply is making a claim it cannot support."),
     ("Bundles of five products at once.", "Try one thing at a time, or you will not know what made a difference."),
     ("Fenugreek megadoses without asking your doctor.", "It can interact with medication for diabetes and thyroid conditions.")],
    "lactation.html")

stage_page(
    "gd.html",
    "Gestational Diabetes: The Testing Kit | Mama Bump Diaries",
    "A meter, strips, lancets and a log book. What the hardware is for, and what is a question for your care team.",
    "Stage two &middot; testing at home",
    "The kit for testing at home.",
    "A meter, strips, lancets and a log. What you test, when, and what the numbers should be is your care team's call. This page is only about the hardware.",
    "gd", "The testing kit",
    """
<h2>What to know about the kit</h2>
<h3>The meter and the strips have to match</h3>
<p>Test strips are made for one meter family and will not work in another. That is why a starter kit with the meter, 100 strips and 100 lancets is the cheapest way in: after that you buy strips that match the meter you have, and strips are the cost that recurs.</p>
<h3>Lancets: 30 gauge, and enough of them</h3>
<p>Thinner needles hurt less, and 30 gauge is the usual size for home testing. The count is what stops you reusing one: with 200 in the box there is no reason to ration them, and reusing a lancet is where sore fingers come from.</p>
<h3>Keep a written log</h3>
<p>Many clinics still ask for a written record at each appointment: fasting, then after each meal, with what you ate. A paper log lives in the bag with the meter and gets handed over at the desk, which is easier than scrolling a phone in an exam room.</p>
<h3>Food and drink, without the claims</h3>
<p>Sugar-free drink mixes and snacks are on the shelf next to the meters for a reason, and the useful habit is reading total carbohydrate on the label rather than looking for "no added sugar". What to eat, and how many carbs per meal, is your dietitian's call.</p>
<h3>Not medical advice</h3>
<p>Targets, testing times and treatment all come from your OB, midwife or endocrinologist. Nothing on this page replaces that, and a monitor you bought without your team is not a plan.</p>
""",
    [("A continuous glucose monitor bought on your own.", "Only use one if your care team recommends it; the readings need interpreting."),
     ("Test strips that do not match your meter.", "The most common expensive mistake in this category."),
     ("A gestational diabetes diet book before your dietitian.", "You will be given a plan that is specific to you, and the book will contradict it.")],
    "gd.html")

# all stages page
ld = jsonld({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Every stage",
             "inLanguage": "en-US", "url": page_url("everything.html"),
             "isPartOf": {"@type": "WebSite", "name": "Mama Bump Diaries", "url": page_url("")}},
            crumb_ld("everything.html", "Every stage"))
ev = head("Every Stage, One Page Each | Mama Bump Diaries",
          "All twelve stage pages in order, from the third trimester to the first toys, with what each one covers.",
          "everything.html", ld)
ev += crumbs("everything.html", "Every stage")
ev += hero("The whole list", "Every stage, one page each.",
           "Twelve pages, in the order you will need them. Each one is a short guide plus the few things worth buying for that stage.")
ev += """<section class="section"><div class="wrap"><div class="stages">%s</div></div></section>""" % "".join(
    '<a class="stage" href="%s"><span class="stage-name">%s</span><span class="stage-when">%s</span></a>'
    % (h, n, w) for h, n, w in ALL_PAGES)
ev += FOOT
write("everything.html", ev)

# rebuild sitemap + robots with every page, and refresh the keep-reading and footer blocks
ALL_URLS = [""] + [h for h, n, w in ALL_PAGES] + ["top-picks.html", "everything.html", "about.html", "disclosure.html"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<!-- Generated by build.py for %s. Re-run with SITE_URL=https://your-address/ to change the address. -->' % SITE,
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in ALL_URLS:
    sm.append("  <url><loc>%s</loc><changefreq>weekly</changefreq><priority>%s</priority></url>"
              % (page_url(p), "1.0" if p == "" else "0.8"))
sm.append("</urlset>\n")
write("sitemap.xml", "\n".join(sm))

robots = "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE
write("robots.txt", robots)

# patch the pages written before the expansion: full keep-reading list and full footer nav
FOOT_NAV = ALL_PAGES + [("top-picks.html", "Top picks", ""), ("everything.html", "Every stage", ""),
                       ("about.html", "About", ""), ("disclosure.html", "Disclosure", "")]
foot_links = "".join('<li><a href="%s">%s</a></li>' % (h, n) for h, n, w in FOOT_NAV)
kr = keep_reading("__none__")
for f in ["index.html", "pregnancy.html", "recovery.html", "feeding.html", "sleep.html", "onthego.html",
          "top-picks.html", "about.html", "disclosure.html", "hospital.html", "bottles.html", "bath.html",
          "play.html", "travel.html", "lactation.html", "gd.html", "everything.html"]:
    try:
        s = io.open(f, encoding="utf-8").read()
    except IOError:
        continue
    s = re.sub(r'<ul class="foot-links">.*?</ul>', '<ul class="foot-links">%s</ul>' % foot_links, s, flags=re.S)
    s = re.sub(r'<section class="section"><div class="wrap">\s*<div class="section-head"><h2>Keep reading</h2></div>.*?</section>',
               kr, s, flags=re.S)
    io.open(f, "w", encoding="utf-8").write(s)

print("expansion built:", len(ALL_URLS), "urls")
