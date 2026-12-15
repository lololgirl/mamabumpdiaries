# -*- coding: utf-8 -*-
"""Builds the Mama Bump Diaries static site.
Product data lives in products.txt and is read by the browser at runtime,
so adding a product never needs a rebuild. Rebuild only for structural changes.
Usage:  python3 build.py            (sitemap keeps a placeholder address)
        SITE_URL=https://x.y/ python3 build.py
"""
import os, io, re

SITE = os.environ.get("SITE_URL", "").rstrip("/")
TOKEN = SITE if SITE else "SITE_URL"

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='6' fill='%23FCF7F0'/%3E"
           "%3Ccircle cx='16' cy='16' r='6' fill='%238A3A4A'/%3E%3C/svg%3E")

NAV = [("pregnancy.html", "Pregnancy"), ("sleep.html", "Sleep"), ("feeding.html", "Feeding"),
       ("recovery.html", "Recovery"), ("onthego.html", "On the go"), ("top-picks.html", "Top picks")]

FONTS = ("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600"
         "&family=Karla:wght@400;500;700&display=swap")


def head(title, desc, active, jsonld="", body_class=""):
    nav = "".join(
        '<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == active else "", t)
        for h, t in NAV)
    ld = ('<script type="application/ld+json">%s</script>' % jsonld) if jsonld else ""
    return """<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Mama Bump Diaries">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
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
""" % dict(title=title, desc=desc, fav=FAVICON, fonts=FONTS, ld=ld, nav=nav, bc=body_class)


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


def hero(kicker, h1, lede, actions=""):
    return """<section class="hero"><div class="wrap"><div class="hero-grid"><div>
<p class="kicker">%s</p>
<h1>%s</h1>
<p class="lede">%s</p>
%s
</div></div></div></section>""" % (kicker, h1, lede, actions)


def picks_section(cat, heading, note, limit="0"):
    top = ' data-top="yes"' if cat == "top" else ""
    catattr = "" if cat == "top" else ' data-cat="%s"' % cat
    lim = ' data-limit="%s"' % limit if limit != "0" else ""
    return """<section class="section"><div class="wrap">
<div class="section-head"><h2>%s</h2></div>
%s
<ul class="picks" data-products%s%s%s hidden></ul>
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
home_art = """<div class="hero-art" aria-hidden="true">
<svg viewBox="0 0 240 280" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
<path d="M26 252V134a94 94 0 0 1 188 0v118"/>
<path d="M120 252v-74"/>
<path d="M120 210c-23-4-33-19-33-36 21 0 33 13 33 32"/>
<path d="M120 228c23-4 33-19 33-36-21 0-33 13-33 32"/>
<circle cx="120" cy="96" r="25"/>
<path d="M62 134h116" stroke-dasharray="2 8"/>
</svg>
<p><b>One page per stage.</b> Pregnancy, the hospital bag, the first two weeks, the blur after.</p>
</div>"""

home = head(
    "Mama Bump Diaries: the short list for pregnancy and new moms",
    "One short list per stage, from the third trimester to the first three months. A plain reason for every item, no prices, no paid placements.",
    "index.html",
    '{"@context":"https://schema.org","@type":"WebSite","name":"Mama Bump Diaries","inLanguage":"en-US"}')
home += """<section class="hero"><div class="wrap"><div class="hero-grid"><div>
<p class="kicker">Mama Bump Diaries</p>
<h1>The short list for the bump, the birth and <em>the blur after</em>.</h1>
<p class="lede">Five stage pages, a handful of items on each, and one plain reason for every item. No eighty-item registry, no prices that were true last Tuesday.</p>
<div class="hero-actions">
  <a class="btn" href="top-picks.html">Start with the top picks</a>
  <a class="link-quiet" href="about.html">How this list is made</a>
</div>
</div>""" + home_art + """</div></div></section>"""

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
         ("onthego.html", "backpack", "On the go", "The bag, the caddy, and the first trip out.", "onthego")]

tiles_html = "".join(
    '<li class="tile"><a href="%s">%s<span class="tile-name">%s</span>'
    '<span class="tile-note">%s</span><span class="tile-count" data-count="%s">&nbsp;</span></a></li>'
    % (h, ICONS.get(t, ""), n, note, c) for h, t, n, note, c in tiles)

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
    ld = ('{"@context":"https://schema.org","@type":"CollectionPage","name":"%s","description":"%s",'
          '"inLanguage":"en-US","isPartOf":{"@type":"WebSite","name":"Mama Bump Diaries"}}'
          % (title.replace('"', ''), desc.replace('"', '')))
    html = head(title, desc, active, ld)
    html += hero(kicker, h1, lede)
    html += picks_section(cat, picks_heading, "")
    html += prose(guide)
    html += prose(skip(skip_items))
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


stage_page(
    "pregnancy.html",
    "Third Trimester Gear That Actually Helps | Mama Bump Diaries",
    "What is worth buying in the last weeks of pregnancy: sleep support, belly care, and the hospital bag you pack at 36 weeks.",
    "Stage one &middot; 28 to 40 weeks",
    "The third trimester, and the bag you pack at the end of it.",
    "Your body has opinions about sleep now, and the list of things that genuinely help is shorter than the internet says. Two items earn a place here, and the notes below matter more than either.",
    "pregnancy", "The two that help",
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
<p>Nipple preference is real, and it changes. Two bottles of one shape tell you whether your baby will take it, and whether you like washing it, before you own a cupboard of the wrong one. If you are combination feeding, paced feeding keeps the bottle from becoming the easier option by accident.</p>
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
    "You go home with a stack of pads, a plastic bottle and instructions to rest. Here is the part that gets skipped, and the two things worth buying before you go in.",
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
ld = ('{"@context":"https://schema.org","@type":"CollectionPage","name":"Top picks",'
      '"inLanguage":"en-US","isPartOf":{"@type":"WebSite","name":"Mama Bump Diaries"}}')
tp = head("Top Picks: The Short List | Mama Bump Diaries",
          "The six things we would put in front of a friend first, from the whole Mama Bump Diaries list.",
          "top-picks.html", ld)
tp += hero("The short list", "Top picks, in one place.",
           "If you only read one page, read this one. Six items that solve something that comes up in the first three months, in the order we would buy them.")
tp += picks_section("top", "The six", "")
tp += prose("""
<h2 style="font-size:1.42rem;margin:0 0 14px">How to read this list</h2>
<p>These are not the most popular items on Amazon, they are the ones we would hand to a friend with a due date. Each stage page has the longer reasoning and the things we would leave on the shelf, which is often the more useful half.</p>
<p>If you are still pregnant, start with the <a href="pregnancy.html">third trimester page</a>. If you are already home, the <a href="recovery.html">first two weeks</a> is the one that matters today.</p>
""")
tp += keep_reading("top-picks.html")
tp += FOOT
write("top-picks.html", tp)

# ---------------------------------------------------------------- about
ab = head("About Mama Bump Diaries", "Why this list is short, how a product gets on it, and what we do not do.",
          "about.html", '{"@context":"https://schema.org","@type":"AboutPage","name":"About Mama Bump Diaries","inLanguage":"en-US"}')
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
          "disclosure.html", '{"@context":"https://schema.org","@type":"WebPage","name":"Affiliate disclosure and privacy","inLanguage":"en-US"}')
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
<h2>Contact</h2>
<p>Questions, corrections or a product you think belongs on the list: message the Mama Bump Diaries page on Facebook.</p>
""")
di += FOOT
write("disclosure.html", di)

# ---------------------------------------------------------------- 404
nf = head("Page not found | Mama Bump Diaries", "That page is not here.", "")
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
      '<!-- Generated by build.py. Run: SITE_URL=https://your-address/ python3 build.py -->',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in pages:
    sm.append("  <url><loc>%s/%s</loc><changefreq>weekly</changefreq><priority>%s</priority></url>"
              % (TOKEN, p, "1.0" if p == "" else "0.8"))
sm.append("</urlset>\n")
write("sitemap.xml", "\n".join(sm))

print("built:", sorted(os.listdir(".")))
