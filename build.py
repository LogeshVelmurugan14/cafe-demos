"""Builds one demo site per cafe into <slug>/index.html: python build.py
Shared files: assets/site.css, assets/site.js, assets/img/*.webp (stock photos from Unsplash, see fetch_images.py)."""
import html, pathlib, re, urllib.parse
import hashlib
VER = hashlib.md5((pathlib.Path(__file__).parent / "assets/site.css").read_bytes() + (pathlib.Path(__file__).parent / "assets/site.js").read_bytes()).hexdigest()[:8]  # changes whenever CSS/JS change, so browsers refetch

ROOT = pathlib.Path(__file__).parent
IMG = ROOT / "assets" / "img"

# Name, city, phone, rating, reviews and Maps link come from each cafe's Google Maps listing.
# Everything else (menu, prices, copy, photos) is sample content for the pitch.
CAFES = [
    dict(slug="cupverse-cafe", name="Cupverse Cafe", short="Cupverse", mono="C", city="Coimbatore",
         phone="+91 82207 10970", rating=4.8, reviews=2488,
         maps="https://www.google.com/maps/place/?q=place_id:ChIJoXr0pkpbqDsRKVlYwK4JrPY",
         primary="#5b3df5", secondary="#ffb347",
         h1=("A whole universe", "in every cup"), tagline="Specialty coffee, waffles and slow evenings in the heart of Coimbatore.",
         heroes=["hero-latte-art", "hero-interior-1", "hero-pour"], about=["about-beans", "latte"],
         menu={"Coffee": [("latte", "Signature Latte", "Velvety espresso, silky steamed milk.", "₹180"),
                          ("frappe", "Cookie Frappé", "Blended, chilled and topped with cream.", "₹220"),
                          ("iced-coffee", "Iced Americano", "Double shot over ice, clean and bold.", "₹160")],
               "Bites": [("waffle", "Berry Waffle", "Crisp Belgian waffle with fresh berries.", "₹240"),
                         ("sandwich", "Grilled Sandwich", "Toasted, cheesy, made to order.", "₹190"),
                         ("fries", "Classic Fries", "Golden, crispy and lightly salted.", "₹130")],
               "Desserts": [("cheesecake", "Baked Cheesecake", "Creamy, rich, with a buttery base.", "₹260"),
                            ("choco-shake", "Choco Shake", "Thick chocolate shake with cream.", "₹210"),
                            ("pastries", "Fresh Pastries", "Baked every morning, gone by evening.", "₹150")]},
         favs=["heart-latte", "waffle", "frappe", "cheesecake-coffee", "choco-shake"],
         gallery=["hero-interior-1", "latte", "waffle", "hero-pour", "pastries", "about-friends"]),
    dict(slug="makkah-cafe", name="Makkah Cafe", short="Makkah", mono="M", city="Bangalore",
         phone="+91 70195 79745", rating=4.4, reviews=3771,
         maps="https://www.google.com/maps/place/?q=place_id:ChIJNxZnkdQVrjsR0SEC9AOooJQ",
         primary="#0f7a55", secondary="#f2b134",
         h1=("Bangalore's", "favourite chai stop"), tagline="Steaming chai, crispy samosas and conversations that last for hours.",
         heroes=["hero-interior-2", "hero-pour", "hero-barista"], about=["chai-pots", "tea-cookies"],
         menu={"Chai": [("chai-pots", "Kulhad Chai", "Slow-brewed and served in clay.", "₹30"),
                        ("tea-cookies", "Chai & Biscuits", "The classic evening combo.", "₹50"),
                        ("latte", "Cafe Coffee", "Strong, milky and comforting.", "₹40")],
               "Snacks": [("samosa", "Chicken Samosa", "Golden, crisp and freshly fried.", "₹40"),
                          ("sandwich", "Bun Maska Toast", "Soft bun, generous butter.", "₹50"),
                          ("fries", "Masala Fries", "Crispy fries with house spice.", "₹90")],
               "Meals": [("burger", "Makkah Burger", "Juicy patty, fresh veggies.", "₹150"),
                         ("egg-toast", "Egg Toast", "Sunny-side up on toasted bread.", "₹80"),
                         ("pasta", "Spicy Pasta", "Penne in a fiery tomato sauce.", "₹160")]},
         favs=["chai-pots", "samosa", "tea-cookies", "burger", "egg-toast"],
         gallery=["hero-interior-2", "chai-pots", "samosa", "hero-barista", "tea-cookies", "about-friends"]),
    dict(slug="the-bloom-cafe", name="The Bloom", short="The Bloom", mono="B", city="Bangalore",
         phone="+91 72597 43546", rating=4.4, reviews=3023,
         maps="https://www.google.com/maps/place/?q=place_id:ChIJ_9vE1GMVrjsRwTjBNrqXpXQ",
         primary="#c2416b", secondary="#f6c1d0",
         h1=("Cafe & patisserie,", "baked with love"), tagline="Flaky croissants, dreamy cheesecakes and coffee worth slowing down for.",
         heroes=["hero-interior-3", "hero-latte-art", "hero-interior-1"], about=["pastries", "croissant"],
         menu={"Bakes": [("croissant", "Butter Croissant", "Flaky layers, baked fresh at dawn.", "₹160"),
                         ("pastries", "Pastry Box", "A daily pick of our best bakes.", "₹420"),
                         ("waffle", "Strawberry Waffle", "Light, crisp, berry-topped.", "₹260")],
               "Cakes": [("cheesecake", "Classic Cheesecake", "Creamy and light, berry compote.", "₹280"),
                         ("cheesecake-coffee", "Cheesecake & Coffee", "Our most-loved pairing.", "₹380"),
                         ("strawberry-shake", "Berry Shake", "Fresh strawberries, blended thick.", "₹220")],
               "Coffee": [("latte", "Flat White", "Double ristretto, micro-foam milk.", "₹190"),
                          ("heart-latte", "Rose Latte", "Floral, smooth and pretty in pink.", "₹230"),
                          ("iced-coffee", "Iced Latte", "Chilled espresso and milk.", "₹200")]},
         favs=["croissant", "cheesecake", "heart-latte", "strawberry-shake", "pastries"],
         gallery=["hero-interior-3", "croissant", "cheesecake", "hero-latte-art", "pastries", "heart-latte"]),
    dict(slug="cafe-du-lamour", name="Café du L'Amour", short="du L'Amour", mono="L", city="Bangalore",
         phone="+91 81234 61873", rating=4.7, reviews=1457,
         maps="https://www.google.com/maps/place/?q=place_id:ChIJ9zgfLQAVrjsRTCzkLTZ6OiQ",
         primary="#b4233c", secondary="#ff9e6d",
         h1=("The cafe of love,", "one cup at a time"), tagline="Date nights, best-friend brunches and coffee made with a little extra love.",
         heroes=["hero-interior-1", "hero-latte-art", "hero-interior-2"], about=["heart-latte", "about-friends"],
         menu={"Coffee": [("heart-latte", "Love Mocha", "Dark chocolate meets bold espresso.", "₹210"),
                          ("latte", "Cappuccino", "Classic, foamy and balanced.", "₹170"),
                          ("frappe", "Caramel Frappé", "Iced, blended, caramel swirl.", "₹230")],
               "Mains": [("pasta", "Arrabbiata Pasta", "Penne in spicy tomato sauce.", "₹320"),
                         ("spaghetti", "Creamy Spaghetti", "Rich, cheesy and comforting.", "₹340"),
                         ("burger", "Amour Burger", "Stacked, juicy, house sauce.", "₹290")],
               "Shakes": [("strawberry-shake", "Strawberry Shake", "Fresh, thick and pink.", "₹190"),
                          ("choco-shake", "Choco Hazelnut", "Dense, sweet, unforgettable.", "₹220"),
                          ("cheesecake", "Cheesecake Slice", "The perfect sweet ending.", "₹250")]},
         favs=["heart-latte", "spaghetti", "strawberry-shake", "burger", "frappe"],
         gallery=["hero-interior-1", "heart-latte", "pasta", "hero-interior-2", "strawberry-shake", "about-friends"]),
    dict(slug="the-entrance-cafe", name="The Entrance Cafe", short="The Entrance", mono="E", city="Chennai",
         phone="+91 79046 86050", rating=4.1, reviews=1769,
         maps="https://www.google.com/maps/place/?q=place_id:ChIJp9Nl00BlUjoRcdUBA8VmuWE",
         primary="#0b6ea8", secondary="#ffc857",
         h1=("Step in. Slow down.", "Stay a while"), tagline="Filter coffee, loaded burgers and the comfiest corner in Chennai.",
         heroes=["hero-barista", "hero-interior-2", "hero-pour"], about=["about-friends", "iced-coffee"],
         menu={"Coffee": [("latte", "Filter Coffee", "Classic Chennai decoction, frothed high.", "₹60"),
                          ("iced-coffee", "Cold Brew", "Steeped overnight, smooth finish.", "₹180"),
                          ("frappe", "Mocha Frappé", "Chocolate, coffee, ice and cream.", "₹210")],
               "Burgers": [("burger", "Loaded Burger", "Juicy patty, cheese, house sauce.", "₹240"),
                           ("sandwich", "Club Sandwich", "Triple-decker, toasted crisp.", "₹200"),
                           ("fries", "Peri Peri Fries", "Crispy fries with a spicy kick.", "₹150")],
               "Sweet": [("waffle", "Nutella Waffle", "Warm waffle, chocolate drizzle.", "₹220"),
                         ("choco-shake", "Thick Shake", "Ask for today's flavours.", "₹190"),
                         ("cheesecake", "Cheesecake", "Creamy and just sweet enough.", "₹240")]},
         favs=["burger", "latte", "fries", "waffle", "iced-coffee"],
         gallery=["hero-barista", "burger", "latte", "hero-interior-2", "fries", "waffle"]),
]

SVG = {
    "arrow": '<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>',
    "call": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-3.2-.8-2.7-1.1-4.4-3.8-4.5-4-.1-.2-1.1-1.4-1.1-2.7s.7-1.9.9-2.2c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.5 1.9 1 .9 1.9 1.2 2.2 1.3.3.1.4.1.6-.1l.9-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.3z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "left": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M15 18 9 12l6-6"/></svg>',
    "right": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>',
    "up": '<svg class="up" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="m6 15 6-6 6 6"/></svg>',
}

def alt(name): return name.replace("hero-", "").replace("about-", "").replace("-", " ").strip().capitalize()

def size(name):
    from PIL import Image
    with Image.open(IMG / f"{name}.webp") as im:
        return im.size

def img(name, eager=False):
    w, h = size(name)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="../assets/img/{name}.webp" width="{w}" height="{h}" alt="{html.escape(alt(name))}" {load}>'

def btn(label, href, cls, icon="arrow", extra=""):
    return (f'<a class="btn {cls}" href="{href}" {extra}><span class="roll"><span>{label}</span>'
            f'<span aria-hidden="true">{label}</span></span>{SVG[icon]}</a>')


def page(c):
    e = {k: html.escape(str(v), quote=True) for k, v in c.items() if isinstance(v, (str, int, float))}
    digits = re.sub(r"\D", "", c["phone"])
    tel, wa = f"tel:+{digits}", f"https://wa.me/{digits}"
    reviews = f"{c['reviews']:,}"
    map_src = "https://maps.google.com/maps?output=embed&z=15&q=" + urllib.parse.quote(f"{c['name']} {c['city']}")
    l1, l2 = (html.escape(x) for x in c["h1"])

    slides = "".join(f'<div class="swiper-slide">{img(h, eager=i == 0)}</div>' for i, h in enumerate(c["heroes"]))
    dots = "".join(f'<button class="{"on" if i == 0 else ""}" aria-label="Slide {i+1}"></button>' for i in range(len(c["heroes"])))
    tabs, panels = "", ""
    for i, (cat, items) in enumerate(c["menu"].items()):
        pid = f"menu-{i}"
        tabs += f'<button class="tab" role="tab" aria-selected="{str(i == 0).lower()}" aria-controls="{pid}">{html.escape(cat)}</button>'
        cards = "".join(
            f'<article class="dish fade-up"><figure>{img(p)}<span class="price">{pr}</span></figure>'
            f'<div class="body"><h3>{html.escape(n)}</h3><p>{html.escape(d)}</p></div></article>'
            for p, n, d, pr in items)
        panels += f'<div class="menu-grid panel" id="{pid}" role="tabpanel"{" hidden" if i else ""}>{cards}</div>'
    all_items = {p: n for items in c["menu"].values() for p, n, _, _ in items}
    favs = "".join(f'<div class="swiper-slide"><article class="arch"><figure>{img(f)}</figure><h3>{html.escape(all_items.get(f, alt(f)))}</h3><p>Guest favourite</p></article></div>' for f in c["favs"])
    gallery = "".join(f'<figure class="clip-img">{img(g)}</figure>' for g in c["gallery"])
    cats = "".join(f'<li><a href="#menu">{html.escape(k)}</a></li>' for k in c["menu"])
    marquee = " ".join(f"<span>{html.escape(n)}</span>" for n in list(all_items.values())[:6]) * 2

    return f"""<!DOCTYPE html>
<html lang="en" class="js-reveal">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex">
<title>{e['name']} | Cafe in {e['city']}</title>
<meta name="description" content="{e['name']}, {e['city']}. {e['tagline']}">
<meta name="theme-color" content="{e['primary']}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="preload" as="image" href="../assets/img/{c['heroes'][0]}.webp" fetchpriority="high">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,600;0,700;1,600&family=Great+Vibes&display=swap">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css">
<link rel="stylesheet" href="../assets/site.css?v={VER}">
<style>:root{{--primary:{c['primary']};--secondary:{c['secondary']}}}</style>
<noscript><style>html.js-reveal [data-split]{{visibility:visible}}html.js-reveal .fade-up{{opacity:1;transform:none}}html.js-reveal .clip-img{{clip-path:none}}</style></noscript>
</head>
<body data-name="{e['name']}" data-wa="{digits}">

<div class="topbar"><div class="container">
  <span><span class="star">✦</span> Website concept<span class="hide-sm"> by Logesh Velmurugan</span> · not official site</span>
  <span class="hide-xs"><span class="hide-sm">{e['city']} · </span><a href="{tel}">{e['phone']}</a></span>
</div></div>

<header class="header"><div class="container">
  <a class="logo" href="#top"><i>{e['mono']}</i>{e['short']}</a>
  <nav class="menu" aria-label="Main"><a href="#about">About</a><a href="#menu">Menu</a><a href="#favourites">Favourites</a><a href="#gallery">Gallery</a><a href="#visit">Visit</a></nav>
  <div class="header-cta">{btn("WhatsApp", wa, "btn-ghost", "wa", 'target="_blank" rel="noopener"')}{btn("Reserve a table", "#reserve", "btn-primary", extra="data-reserve")}</div>
  <button class="burger" aria-label="Open menu" aria-expanded="false"><span></span><span></span></button>
</div></header>

<nav class="drawer" aria-label="Mobile">
  <a href="#about">About</a><a href="#menu">Menu</a><a href="#favourites">Favourites</a><a href="#gallery">Gallery</a><a href="#visit">Visit</a>
  {btn("Reserve a table", "#reserve", "btn-primary", extra="data-reserve")}
</nav>

<main id="top">
<section class="hero" aria-label="Welcome">
  <div class="swiper"><div class="swiper-wrapper">{slides}</div></div>
  <div class="container hero-content">
    <span class="eyebrow">Welcome to {e['name']}</span>
    <h1 data-split>{l1} <em>{l2}</em></h1>
    <p>{e['tagline']}</p>
    <div class="actions">{btn("Explore the menu", "#menu", "btn-primary")}{btn("Reserve a table", "#reserve", "btn-ghost", extra="data-reserve")}</div>
    <div class="hero-stats">
      <div><b><span data-count="{c['rating']}">{c['rating']}</span>★</b><small>Google rating</small></div>
      <div><b><span data-count="{c['reviews']}">{reviews}</span>+</b><small>Happy reviews</small></div>
      <div><b>{e['city']}</b><small>Find us on Maps</small></div>
    </div>
  </div>
  <div class="hero-dots">{dots}</div>
  <span class="scroll-cue" aria-hidden="true"></span>
</section>

<section id="about"><div class="container about-grid">
  <div class="about-media">
    <div class="img-main clip-img">{img(c['about'][0])}</div>
    <div class="img-float fade-up">{img(c['about'][1])}</div>
    <div class="badge fade-up"><b>{c['rating']}</b><div><span class="stars">★★★★★</span><small>{reviews} Google reviews</small></div></div>
  </div>
  <div>
    <span class="eyebrow fade-up">Our story</span>
    <h2 class="title" data-split>Made fresh, served with <em>heart</em></h2>
    <p class="lead fade-up">{e['name']} is a favourite in {e['city']} for good food, great coffee and a space that feels like home. Every order is made fresh, every guest is welcomed like a regular.</p>
    <ul class="features">
      <li class="fade-up"><i>☕</i><div><b>Freshly made, every time</b><p>Brewed and cooked to order, never sitting on a shelf.</p></div></li>
      <li class="fade-up"><i>🛋️</i><div><b>A space to slow down</b><p>Catch up with friends, work a little or just unwind.</p></div></li>
      <li class="fade-up"><i>💬</i><div><b>Loved by {reviews}+ guests</b><p>A {c['rating']}★ rating on Google, earned one cup at a time.</p></div></li>
    </ul>
    <div class="fade-up">{btn("See what's cooking", "#menu", "btn-primary")}</div>
  </div>
</div></section>

<div class="marquee" aria-hidden="true"><div class="marquee-track">{marquee}</div></div>

<section id="menu"><div class="container">
  <div class="head"><span class="eyebrow fade-up">Taste the menu</span><h2 class="title" data-split>Our <em>menu</em></h2>
    <p class="lead fade-up">A few of the things people come back for again and again.</p></div>
  <div class="tabs fade-up" role="tablist">{tabs}</div>
  {panels}
  <p class="sample-note">Sample menu and stock photos for this demo. Your real dishes, photos and prices go here.</p>
</div></section>

<section id="favourites" class="favs"><div class="container">
  <div class="head"><span class="eyebrow fade-up">Most loved</span><h2 class="title" data-split>Guest <em>favourites</em></h2></div>
  <div class="swiper fade-up"><div class="swiper-wrapper">{favs}</div></div>
  <div class="slider-nav"><button class="prev" aria-label="Previous">{SVG['left']}</button><button class="next" aria-label="Next">{SVG['right']}</button></div>
</div></section>

<section><div class="container">
  <div class="rating fade-up">
    <div><div class="score"><span data-count="{c['rating']}">{c['rating']}</span></div><div class="stars">★★★★★</div></div>
    <div><h2 class="title">Rated {c['rating']} by {reviews} guests</h2><p>Real reviews from real guests on Google. See what {e['city']} says about {e['name']}.</p></div>
    {btn("Read reviews", e['maps'], "btn-light", extra='target="_blank" rel="noopener"')}
  </div>
</div></section>

<section id="gallery" style="padding-top:0"><div class="container">
  <div class="head"><span class="eyebrow fade-up">Moments</span><h2 class="title" data-split>Inside <em>{e['short']}</em></h2></div>
  <div class="gallery">{gallery}</div>
</div></section>

<section id="visit" style="padding-top:0"><div class="container">
  <div class="head"><span class="eyebrow fade-up">Come say hi</span><h2 class="title" data-split>Visit <em>us</em></h2></div>
  <div class="visit-grid">
    <div class="map fade-up" data-src="{html.escape(map_src)}"></div>
    <div class="info fade-up">
      <div class="info-row"><i>{SVG['pin']}</i><div><b>Location</b><p>{e['city']}</p><a href="{e['maps']}" target="_blank" rel="noopener">Open in Google Maps →</a></div></div>
      <div class="info-row"><i>{SVG['call']}</i><div><b>Call us</b><a href="{tel}">{e['phone']}</a></div></div>
      <div class="info-row"><i>{SVG['clock']}</i><div><b>Opening hours</b><p>Add your timings here</p></div></div>
      {btn("Get directions", e['maps'], "btn-primary", "pin", 'target="_blank" rel="noopener"')}
    </div>
  </div>
</div></section>

<section class="cta">
  <div class="bg" data-parallax="15">{img(c['heroes'][1])}</div>
  <div class="container">
    <span class="eyebrow">See you soon</span>
    <h2 class="title" data-split>Your table is <em>waiting</em></h2>
    <p class="fade-up">Book ahead for birthdays, dates and weekend brunch. We'll keep a good spot for you.</p>
    <div class="actions fade-up">{btn("Reserve a table", "#reserve", "btn-light", extra="data-reserve")}{btn("WhatsApp us", wa, "btn-ghost", "wa", 'target="_blank" rel="noopener"')}</div>
  </div>
</section>
</main>

<footer class="footer"><div class="container">
  <div class="footer-grid">
    <div><a class="logo" href="#top"><i>{e['mono']}</i>{e['short']}</a><p>{e['tagline']}</p></div>
    <div><h4>Quick links</h4><ul><li><a href="#about">About</a></li><li><a href="#menu">Menu</a></li><li><a href="#favourites">Favourites</a></li><li><a href="#gallery">Gallery</a></li><li><a href="#visit">Visit</a></li></ul></div>
    <div><h4>Menu</h4><ul>{cats}</ul></div>
    <div><h4>Contact</h4><ul><li><a href="{tel}">{e['phone']}</a></li><li><a href="{wa}" target="_blank" rel="noopener">WhatsApp</a></li><li><a href="{e['maps']}" target="_blank" rel="noopener">{e['city']} · Directions</a></li></ul></div>
  </div>
  <div class="big-name" aria-hidden="true">{e['short']}</div>
  <div class="footer-bottom"><span>© 2026 {e['name']}. Demo concept: stock photos, sample menu.</span><span>Designed &amp; Developed by <a href="https://logeshvelmurugan14.github.io" target="_blank" rel="noopener">Logesh Velmurugan</a></span></div>
</div></footer>

<div class="float" aria-label="Quick contact"><a href="{tel}" aria-label="Call">{SVG['call']}</a><a class="wa" href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp">{SVG['wa']}</a><a href="{e['maps']}" target="_blank" rel="noopener" aria-label="Directions">{SVG['pin']}</a></div>
<div class="mbar"><a href="{tel}">{SVG['call']}Call Now</a><a class="wa" href="{wa}" target="_blank" rel="noopener">{SVG['wa']}WhatsApp</a></div>
<button class="to-top" aria-label="Back to top"><svg class="ring" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22"/></svg>{SVG['up']}</button>

<div class="modal" id="reserve" role="dialog" aria-modal="true" aria-labelledby="reserve-title" aria-hidden="true">
  <div class="sheet">
    <button class="close" aria-label="Close">×</button>
    <span class="eyebrow">Book a table</span>
    <h2 class="title" id="reserve-title">Reserve at {e['short']}</h2>
    <p>Send your details and we'll confirm on WhatsApp.</p>
    <form class="form">
      <label class="full">Name<input name="name" required autocomplete="name"></label>
      <label class="full">Phone<input name="phone" type="tel" required autocomplete="tel" inputmode="tel"></label>
      <label>Date<input name="date" type="date" required></label>
      <label>Time<input name="time" type="time" required></label>
      <label class="full">Guests<select name="guests"><option>2</option><option>3</option><option>4</option><option>5</option><option>6+</option></select></label>
      <div class="full"><button class="btn btn-primary" type="submit"><span class="roll"><span>Send on WhatsApp</span><span aria-hidden="true">Send on WhatsApp</span></span>{SVG['wa']}</button></div>
    </form>
  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/split-type@0.3.4/umd/index.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.14/dist/lenis.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js" defer></script>
<script src="../assets/site.js?v={VER}" defer></script>
</body>
</html>
"""


for c in CAFES:
    out = ROOT / c["slug"] / "index.html"
    out.parent.mkdir(exist_ok=True)
    doc = page(c)
    assert "{" not in doc.split("<body")[1].replace("{{", ""), "unfilled template brace"
    out.write_text(doc, encoding="utf-8")
    print(out.relative_to(ROOT), f"{len(doc.encode()) / 1024:.1f} KB")
