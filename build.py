#!/usr/bin/env python3
"""Builds the Bench support site at the repository root.

GitHub Pages serves this repository from main, root, at https://daria-kopaliani.github.io/benchtickets/.
Sources: source/site.css, source/sheet.css and source/sheets/*.html (the printable templates).
Output: index.html, the three template pages, support/, privacy/, 404.html, sitemap.xml, robots.txt,
favicon.svg and .nojekyll. Then make_pdfs.py prints each template page to its PDF and preview image.

Run: python3 build.py            (pages and PDFs)
     python3 build.py --no-pdf   (pages only)
A second run gives no diff.
"""
import html
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "source")
BASE_URL = "https://daria-kopaliani.github.io/benchtickets"
BASE = "/benchtickets"  # path prefix on GitHub Pages; every internal link uses it

# The App Store (release day). Each call to action links to APP_STORE_URL with the provider token and the
# page's own campaign token (App Analytics then shows installs per page). Every page also gets the Smart App
# Banner. Set APP_STORE_URL = None to go back to "Coming soon to the App Store" with no link and no banner.
APP_ID = "6846767369"
APP_STORE_URL = f"https://apps.apple.com/app/apple-store/id{APP_ID}"
PT_TOKEN = "129414583"  # App Store Connect provider token; public, it is part of every campaign link
HOME_CAMPAIGN = "bt-home"

CONTACT = "daria.kopaliani@gmail.com"
UPDATED = "2026-12-16"          # footer date and sitemap lastmod of the site pages
PRIVACY_UPDATED = "2026-12-16"  # change only when the privacy policy text changes
APP_NAME = "Bench: Jewelry Repair Tickets"

TEMPLATES = [
    {
        "slug": "jewelry-repair-envelope-template",
        "campaign": "bt-envelope",
        "name": "Jewelry repair envelope template",
        "no": "01",
        "title": "Free Jewelry Repair Envelope Template (Printable PDF)",
        "description": "Free printable jewelry repair envelope template: two labels per US Letter sheet, each with "
                       "a numbered claim stub, condition boxes and blank amount fields.",
        "card": "Two envelope labels per sheet, each with a numbered claim stub for the customer.",
        "facts": ["PDF · 1 page · US Letter", "2 labels per sheet", "Free, no sign-up"],
        "sheets": [("env", ["envelope-label", "envelope-label"])],
    },
    {
        "slug": "jewelry-repair-intake-form",
        "campaign": "bt-intake",
        "name": "Jewelry repair intake form",
        "no": "02",
        "title": "Free Jewelry Repair Intake Form (Printable PDF)",
        "description": "Free printable jewelry repair intake form: item, metal and karat, hallmark, stones and "
                       "condition, ring size, work requested, terms and customer signature.",
        "card": "A two-page take-in form: item, metal, stones and condition, work, terms and signature.",
        "facts": ["PDF · 2 pages · US Letter", "Item, stones, condition", "Free, no sign-up"],
        "sheets": [("form", ["intake-1"]), ("form", ["intake-2"])],
    },
    {
        "slug": "jewelry-repair-ticket",
        "campaign": "bt-ticket",
        "name": "Jewelry repair ticket",
        "no": "03",
        "title": "Free Jewelry Repair Ticket Template with Claim Stub (PDF)",
        "description": "Free printable jewelry repair ticket: three two-part claim tickets per US Letter sheet, "
                       "a shop copy and a customer tear-off stub with the same number.",
        "card": "Three two-part tickets per sheet: a shop copy and a customer stub with the same number.",
        "facts": ["PDF · 1 page · US Letter", "3 tickets per sheet", "Free, no sign-up"],
        "sheets": [("tks", ["ticket", "cut", "ticket", "cut", "ticket"])],
    },
    {
        "slug": "jewelry-repair-price-list",
        "campaign": "bt-price-list",
        "name": "Jewelry repair price list",
        "no": "04",
        "title": "Jewelry Repair Price List Template (Free Printable PDF)",
        "description": "Free printable jewelry repair price list template: common repairs with blank price, days "
                       "and notes fields, for the counter or as a trade price list.",
        "card": "Common repairs with blank price and turnaround fields, to post at the counter.",
        "facts": ["PDF · 1 page · US Letter", "20 common repairs", "Free, no sign-up"],
        "sheets": [("grid", ["price-list"])],
    },
    {
        "slug": "jewelry-repair-log",
        "campaign": "bt-log",
        "name": "Jewelry repair log",
        "no": "05",
        "title": "Jewelry Repair Log Template: Free Printable Take-In Log Sheet",
        "description": "Free printable jewelry repair log template: a take-in log sheet with one line per repair: "
                       "date, ticket number, customer, item, work, promised date, status.",
        "card": "One line per take-in: date, ticket number, customer, item, work, promised date and status.",
        "facts": ["PDF · 1 page · US Letter", "30 lines per page", "Free, no sign-up"],
        "sheets": [("grid", ["take-in-log"])],
    },
    {
        "slug": "jewelry-repair-tracking-sheet",
        "campaign": "bt-tracking",
        "name": "Jewelry repair tracking sheet",
        "no": "06",
        "title": "Jewelry Repair Tracker: Free Printable Repair Tracking Sheet",
        "description": "Free printable jewelry repair tracker: a repair tracking sheet with one row per ticket and "
                       "a column for each step, from received to collected.",
        "card": "One row per ticket and a column for each step, from received to collected.",
        "facts": ["PDF · 1 page · US Letter", "28 rows, 6 steps", "Free, no sign-up"],
        "sheets": [("grid", ["tracking-sheet"])],
    },
]

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
           '<path fill="#981e41" d="M10 12h44a6 6 0 0 1 6 6v8a6 6 0 0 0 0 12v8a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6v-8a6 6 0 0 0 0-12v-8a6 6 0 0 1 6-6z"/>'
           '<path d="M42 16v32" stroke="#fff" stroke-width="2.5" stroke-dasharray="4 3.5"/>'
           '<path d="M15 24h20M15 32h20M15 40h13" stroke="#fff" stroke-width="4" stroke-linecap="round"/></svg>\n')

BRAND_MARK = ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
              '<path fill="var(--accent)" d="M10 12h44a6 6 0 0 1 6 6v8a6 6 0 0 0 0 12v8a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6v-8a6 6 0 0 0 0-12v-8a6 6 0 0 1 6-6z"/>'
              '<path d="M42 16v32" stroke="var(--surface)" stroke-width="2.5" stroke-dasharray="4 3.5"/>'
              '<path d="M15 24h20M15 32h20M15 40h13" stroke="var(--surface)" stroke-width="4" stroke-linecap="round"/></svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def read(*parts):
    with open(os.path.join(SRC, *parts), encoding="utf-8") as f:
        return f.read()


def expand(fragment):
    """Repeat the markup between <!--repeat N--> and <!--/repeat-->, N times (table rows on the list sheets)."""
    return re.sub(r"<!--repeat (\d+)-->(.*?)<!--/repeat-->",
                  lambda m: "\n    ".join([m.group(2)] * int(m.group(1))), fragment, flags=re.S)


def write(rel, text):
    target = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def link(path=""):
    """Site path for an internal link: link('support/') -> /benchtickets/support/."""
    return f"{BASE}/{path}"


def store_link(campaign):
    """App Store campaign link: provider token, this page's campaign token, mt=8 (apps)."""
    return f"{APP_STORE_URL}?{urllib.parse.urlencode({'pt': PT_TOKEN, 'ct': campaign, 'mt': '8'})}"


def cta(campaign):
    """The one App Store call to action, with the page's campaign token.
    Without APP_STORE_URL it shows a short 'coming soon' note, no link."""
    if APP_STORE_URL:
        return (f'<p class="store"><a class="btn" href="{esc(store_link(campaign))}">'
                f'Download on the App Store</a></p>')
    return '<p class="store"><span class="soon">Coming soon to the App Store</span></p>'


def page(path, title, description, body, current=None, og_image="assets/app-ticket.jpg", noindex=False,
         updated=UPDATED):
    """Writes one page. Returns (canonical URL, date) for the sitemap."""
    canonical = f"{BASE_URL}/{path}"
    css = read("site.css") + read("sheet.css") if "class=\"sheets\"" in body else read("site.css")
    nav = []
    for href, label, key in ((link("#templates"), "Templates", "templates"),
                             (link("support/"), "Support", "support"),
                             (link("privacy/"), "Privacy", "privacy")):
        cur = ' aria-current="page"' if key == current else ""
        nav.append(f'<a href="{href}"{cur}>{label}</a>')
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    banner = f'<meta name="apple-itunes-app" content="app-id={APP_ID}">\n' if APP_STORE_URL else ""  # Smart App Banner
    canon = "" if noindex else f'<link rel="canonical" href="{esc(canonical)}">\n'
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{banner}<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}{canon}<meta name="theme-color" content="#efedf0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#141116" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(APP_NAME)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(BASE_URL + '/' + og_image)}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="{link('favicon.svg')}" type="image/svg+xml">
<style>
{css}</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="{link()}">{BRAND_MARK}<span><b>Bench</b><small>Jewelry repair tickets</small></span></a>
<nav aria-label="Site">{''.join(nav)}</nav>
</div></header>
<main id="main"><div class="wrap">
{body}
</div></main>
<footer class="site-footer"><div class="wrap">
<span>{esc(APP_NAME)}, an iPhone app by Daria Kopaliani.</span>
<a href="{link('support/')}">Support</a><a href="{link('privacy/')}">Privacy</a><span>Updated {updated}</span>
</div></footer>
</body>
</html>
"""
    write(os.path.join(path, "index.html") if not path.endswith(".html") else path, doc)
    return canonical, updated


def sheets_html(t):
    pages = []
    for kind, parts in t["sheets"]:
        inner = []
        for part in parts:
            if part == "cut":
                inner.append('<div class="cut-h" aria-hidden="true"></div>')
            elif kind == "env":
                inner.append(f'<div class="half">\n{expand(read("sheets", part + ".html"))}</div>')
            else:
                inner.append(expand(read("sheets", part + ".html")))
        pages.append(f'<div class="page {kind}">\n' + "\n".join(inner) + "</div>")
    return '<div class="sheets">\n' + "\n".join(pages) + "\n</div>"


def template_list():
    """One <li> link per template, in site order (support page and 404 page)."""
    return "\n".join(f'<li><a href="{link(t["slug"] + "/")}">{esc(t["name"])}</a></li>' for t in TEMPLATES)


def template_card(t, heading="h3"):
    return (f'<a class="ticket" href="{link(t["slug"] + "/")}">'
            f'<span class="thumb"><img src="{link(t["slug"] + "/preview.png")}" width="600" height="777" '
            f'alt="" loading="lazy"></span>'
            f'<span class="body"><span class="no">No. {t["no"]}</span>'
            f'<{heading}>{esc(t["name"])}</{heading}><p>{esc(t["card"])}</p>'
            f'<span class="go">Free PDF and print page</span></span></a>')


GUIDES = {
    "jewelry-repair-envelope-template": {
        "lead": "A repair envelope travels with the piece from the counter to the bench and back. "
                "This free template gives you two envelope labels per sheet. Each label has a claim stub "
                "for the customer with a blank number line, so you can write or stamp your own ticket numbers.",
        "caption": "The printed sheet: two labels, cut along the dashed lines.",
        "guide": """
<h2>What to write on a repair envelope</h2>
<ul>
<li><strong>The ticket number</strong>, on the label and on the claim stub. Use the same number on both.</li>
<li><strong>The customer:</strong> name and phone number.</li>
<li><strong>The item:</strong> type, a short description, metal and karat, and the hallmark as it is stamped.</li>
<li><strong>The stones:</strong> count, type and color.</li>
<li><strong>The condition:</strong> chipped, loose or missing stones, scratches, cracks, worn prongs, bent parts.</li>
<li><strong>The work:</strong> what the customer asks for, ring size now and wanted, engraving text.</li>
<li><strong>The dates and amounts:</strong> taken in, promised, estimate, deposit and balance. Leave an amount blank until you agree it.</li>
</ul>
<h2>Why the condition notes protect the shop</h2>
<p>Old settings, worn prongs and small chips are easy to miss at the counter and easy to dispute at pickup.
Look at the piece under a loupe with the customer before you take it. Check the boxes for what you both see,
and ask the customer to sign the label. Then the label records the condition before any work started.</p>
<h2>How to use this template</h2>
<ol>
<li>Print the PDF at <strong>Actual size (100%)</strong> on US Letter paper. Each sheet gives two labels.</li>
<li>Cut along the dashed line across the middle. Then cut off each claim stub.</li>
<li>Write or stamp the same number on the label and on its stub. A numbering stamp keeps the numbers in order.</li>
<li>Fill in the label with the customer. After you cut off the stub, the shop copy is about 6 × 5.5 in.
Tape or staple it to a 6 × 9 in envelope or a zip bag of a similar size. For a 3.5 × 6.5 in coin envelope,
fold the shop copy in half across its height (to about 6 × 2.75 in) and staple it on.
You can also print on half-sheet adhesive labels (8.5 × 5.5 in).</li>
<li>Give the stub to the customer, and ask for it at pickup.</li>
</ol>
<p>Use the status boxes on the label to show where the piece is: approved, at the bench, sent out, ready, called, collected.</p>
""",
        "cta": "Bench does this on your iPhone: it numbers the ticket, keeps dated photos of the piece with the "
               "customer's signature, and prints an envelope label and a claim receipt with the ticket number as a QR code.",
    },
    "jewelry-repair-intake-form": {
        "lead": "A good intake form records the piece exactly as it came in: what it is, what it is made of, "
                "the stones and their condition, the work the customer wants, and the customer's signature. "
                "This free two-page form covers all of it, with blank amount fields for your own figures.",
        "caption": "The printed form: page 1 for the take-in, page 2 for more items, changes and pickup.",
        "guide": """
<h2>What this jewelry repair intake form records</h2>
<ul>
<li><strong>Customer:</strong> name, phone, email and how to contact them.</li>
<li><strong>Item:</strong> type, description, metal, karat or fineness, hallmark, ring size now and wanted, engraving text.</li>
<li><strong>Stones:</strong> count, type and color for the center, side and other stones, with chipped, loose and missing boxes.</li>
<li><strong>Condition:</strong> boxes for common faults, notes, and a ring outline to mark the damage.</li>
<li><strong>Work requested:</strong> each service with notes and an amount, then the estimate, deposit and balance.</li>
<li><strong>Take-in terms and signature:</strong> lines for your shop terms, and the customer's signature and date.</li>
</ul>
<h2>How to take in a piece with this form</h2>
<ol>
<li>Write the ticket number at the top. Use the same number on the claim ticket and on the envelope.</li>
<li>Fill in the customer details and the promised date.</li>
<li>Look at the piece under a loupe with the customer. Record the metal, the hallmark and each stone.</li>
<li>Check the condition boxes and mark any damage on the ring outline.</li>
<li>Agree the work. Write each service, the estimate and any deposit.</li>
<li>Read the terms with the customer, then ask them to sign and date the form.</li>
<li>Keep the form with the piece. Give the customer a <a href="{ticket}">claim ticket</a> with the same number.</li>
</ol>
<h2>Page 2: more items, changes and pickup</h2>
<p>Page 2 holds two more items, a record of each changed estimate (date, new estimate and how the customer approved it:
call, text, in person or email), the trade shop when you send a piece out, and the pickup: date, amount received,
how it was paid and the pickup signature.</p>
<h2>Write your own terms</h2>
<p>Write or stamp your shop terms in the terms box. Many shops say that old settings and worn stones can break during
normal repair work, that the shop calls before any work that changes the estimate, how long it keeps unclaimed items,
and that the customer must bring the claim ticket. Check the rules that apply where you work.</p>
""",
        "cta": "Bench takes in the same details on your iPhone, adds dated photos of the front, back, hallmark and damage, "
               "and gets the customer's signature on screen.",
    },
    "jewelry-repair-ticket": {
        "lead": "A two-part repair ticket links the piece to its owner. The shop copy stays with the piece; "
                "the customer keeps the tear-off stub. Both parts carry the same ticket number. "
                "This free template prints three tickets on each US Letter sheet.",
        "caption": "The printed sheet: three tickets, cut along the dashed lines.",
        "guide": """
<h2>How a two-part repair ticket works</h2>
<p>Write or stamp the same number on the shop copy and on the customer stub. The shop copy goes with the piece,
on its envelope or bag. The customer keeps the stub. At pickup, match the stub to the shop copy, and the right piece
goes back to the right person.</p>
<h2>How to use this template</h2>
<ol>
<li>Print the PDF at <strong>Actual size (100%)</strong> on US Letter paper. Each sheet gives three tickets.</li>
<li>Cut along the dashed lines between the tickets.</li>
<li>Write or stamp the same number on both parts of each ticket.</li>
<li>Fill in the shop copy with the customer: item, condition, work, dates and amounts. Ask the customer to sign.</li>
<li>Fill in the stub: name, item, promised date and your shop phone number. Write your short terms on the stub.</li>
<li>Cut off the stub along the dashed line and give it to the customer. Staple the shop copy to the piece's envelope.</li>
</ol>
<h2>When a customer loses the stub</h2>
<p>Look up the ticket by name and phone number, check the customer's ID, and ask them to sign the shop copy
when they collect the piece.</p>
<p>Need more room for the item and its stones? Use the <a href="{intake}">jewelry repair intake form</a>
with the ticket, or the <a href="{envelope}">envelope template</a> for a label with a claim stub.</p>
""",
        "cta": "Bench gives every ticket its number for you, prints a claim receipt for the customer and an envelope "
               "label for the shop, and opens the ticket when you scan its QR code.",
    },
    "jewelry-repair-price-list": {
        "lead": "A printed price list answers the first question at the counter and keeps every quote the same. "
                "This free template lists 20 common jewelry repairs with blank fields for the price, the usual "
                "number of days and notes, so you write your own prices and post the sheet at the counter.",
        "caption": "The printed sheet: common repairs, with blank columns for notes, days and price.",
        "guide": """
<h2>What to put on a jewelry repair price list</h2>
<ul>
<li><strong>One line per common repair:</strong> ring sizing, prong retip and rebuild, stone tightening and setting,
chain solder, clasp replacement, restringing, polish and clean, plating, engraving, watch battery and band links.</li>
<li><strong>Your price for each line.</strong> Write "from" before it when the metal, the size or the number of stones
changes the work.</li>
<li><strong>The usual turnaround in days</strong>, so the counter can give a promised date at once.</li>
<li><strong>Notes for the work that changes the price:</strong> platinum, white gold, hollow or antique pieces,
many small stones.</li>
</ul>
<h2>How to use this template</h2>
<ol>
<li>Print the PDF at <strong>Actual size (100%)</strong> on US Letter paper.</li>
<li>Write your price and the usual number of days on each line. Leave a line blank if you quote that repair at the counter.</li>
<li>Use the lines under "Other services" for your own work.</li>
<li>Write the date at the top, so staff know which list is current. Print a new sheet when your prices change.</li>
<li>Keep one copy at the counter and one at the bench.</li>
</ol>
<h2>Retail and trade price lists</h2>
<p>A trade shop can use the same sheet as a wholesale jewelry repair price list for the stores it works for: write the
trade prices and the turnaround you can promise. A store can use it to compare the trade price with its own counter price.</p>
<p>Agree each estimate with the customer before work starts, and record it on the
<a href="{intake}">intake form</a> or the <a href="{ticket}">repair ticket</a>.</p>
""",
        "cta": "Bench keeps your list of services in the app. Each take-in picks services from the list, and a later "
               "change to the list does not alter tickets you already issued.",
    },
    "jewelry-repair-log": {
        "lead": "A take-in log is one line per repair, in the order the pieces came in. It shows every job the "
                "counter accepted, even when an envelope or a ticket goes missing. This free log sheet has "
                "30 lines on each US Letter page.",
        "caption": "The printed sheet: one line per take-in, with a status column and a key.",
        "guide": """
<h2>What a jewelry repair log records</h2>
<ul>
<li><strong>Date and ticket number</strong> of each take-in, in number order.</li>
<li><strong>Customer and phone</strong>, so you can call when the piece is ready.</li>
<li><strong>Item and work requested</strong>, in a few words.</li>
<li><strong>Promised date</strong>, to see which jobs are due.</li>
<li><strong>Status:</strong> one letter that you update as the job moves.</li>
<li><strong>Collected:</strong> the date and the initials of the person who gave the piece back.</li>
</ul>
<h2>How to use this log</h2>
<ol>
<li>Print the PDF at <strong>Actual size (100%)</strong> on US Letter paper. Keep the pages in a binder at the counter
as your repair log book.</li>
<li>Write one line at every take-in, in ticket number order.</li>
<li>Update the status letter as the job moves: R received, A waiting for approval, B at the bench, S sent out,
Y ready, C collected.</li>
<li>When the customer collects the piece, write the date and your initials.</li>
<li>At the end of each day, check that every ticket number has a line and an envelope.</li>
</ol>
<h2>Log, envelope and ticket together</h2>
<p>Use the same number on the log line, the <a href="{envelope}">repair envelope</a> and the customer's
<a href="{ticket}">claim ticket</a>. To see every open job by step, use the
<a href="{tracker}">repair tracking sheet</a>.</p>
""",
        "cta": "Bench keeps this log for you: every take-in gets the next ticket number, and you can search by "
               "customer, phone, ticket number or item, and see each customer's history.",
    },
    "jewelry-repair-tracking-sheet": {
        "lead": "A repair tracking sheet shows where every job is at a glance. Each row is one ticket, and each "
                "column is one step, from received to collected. This free sheet uses the same six steps as the "
                "Bench repair board.",
        "caption": "The printed sheet: one row per ticket, one column per step.",
        "guide": """
<h2>The six steps</h2>
<ol>
<li><strong>Received:</strong> the piece came in at the counter.</li>
<li><strong>Waiting for approval:</strong> the estimate changed, and you wait for the customer to agree.</li>
<li><strong>At the bench:</strong> the work is in progress.</li>
<li><strong>Sent out:</strong> the piece is with a trade shop or the manufacturer. Write where it went.</li>
<li><strong>Ready:</strong> the work is done and the customer knows.</li>
<li><strong>Collected:</strong> the customer has the piece back.</li>
</ol>
<h2>How to use this tracking sheet</h2>
<ol>
<li>Print the PDF at <strong>Actual size (100%)</strong> on US Letter paper. Pin it near the bench or keep it on a clipboard.</li>
<li>Add a row at take-in: ticket number, customer and item, promised date.</li>
<li>When the job reaches a step, write the date in that step's column.</li>
<li>Check the promised dates every morning. Circle a promised date that has passed while the job is still open.</li>
<li>Start a new sheet each week, and copy the open jobs to it.</li>
</ol>
<h2>When a job is sent out</h2>
<p>Write the trade shop or manufacturer and the date in the "Sent out" column. Then anyone at the counter can tell the
customer where the piece is. Keep one line per take-in in the <a href="{log}">repair log</a>, and agree prices from
your <a href="{pricelist}">repair price list</a>.</p>
""",
        "cta": "Bench is this tracker on your iPhone: the repair board shows each ticket's step, overdue promised "
               "dates stand out, and a sent-out ticket shows where the piece is.",
    },
}


def template_page(t):
    g = GUIDES[t["slug"]]
    links = {"ticket": link("jewelry-repair-ticket/"), "intake": link("jewelry-repair-intake-form/"),
             "envelope": link("jewelry-repair-envelope-template/"), "pricelist": link("jewelry-repair-price-list/"),
             "log": link("jewelry-repair-log/"), "tracker": link("jewelry-repair-tracking-sheet/")}
    guide = g["guide"]
    for key, href in links.items():
        guide = guide.replace("{" + key + "}", href)
    others = "".join(f'<li><a href="{link(o["slug"] + "/")}">{esc(o["name"])}</a></li>'
                     for o in TEMPLATES if o is not t)
    facts = "".join(f"<li>{esc(f)}</li>" for f in t["facts"])
    body = f"""<p class="kicker screen-only">Free printable · No. {t["no"]}</p>
<h1 class="screen-only">{esc(t["name"])}</h1>
<p class="lead screen-only">{esc(g["lead"])}</p>
<div class="actions screen-only">
<a class="btn" href="{link(t["slug"] + "/" + t["slug"] + ".pdf")}" download>Download the free PDF</a>
<button class="btn ghost" type="button" onclick="window.print()">Print this page</button>
</div>
<ul class="facts screen-only">{facts}</ul>
<figure class="preview" aria-label="Printable {esc(t["name"].lower())}">
{sheets_html(t)}
<figcaption class="screen-only">{esc(g["caption"])} Printing this page prints only the template.</figcaption>
</figure>
<div class="guide screen-only">
{guide.strip()}
</div>
<aside class="cta screen-only" aria-label="The Bench app">
<h2>Rather fill it in on your iPhone?</h2>
<p>{esc(g["cta"])}</p>
{cta(t["campaign"])}
</aside>
<nav class="screen-only" aria-label="More templates">
<h2>More free templates</h2>
<ul class="more">{others}</ul>
</nav>"""
    return page(t["slug"] + "/", t["title"], t["description"], body,
                current="templates", og_image=t["slug"] + "/preview.png")


def home():
    cards = "\n".join(template_card(t) for t in TEMPLATES)
    body = f"""<section class="hero">
<div>
<p class="kicker">For the jewelry repair counter</p>
<h1>Jewelry repair tickets on your iPhone</h1>
<p class="lead">Bench replaces paper repair envelopes. Take in a piece with dated photos and the customer's signature,
print the claim receipt and the envelope label, and follow every job on one repair board.</p>
{cta(HOME_CAMPAIGN)}
<p class="note">Three take-in tickets are free. Bench Unlimited, a one-time in-app purchase, unlocks new take-ins.
Your existing tickets always stay open, printable and exportable.</p>
</div>
<figure>
<img src="{link('assets/app-ticket.jpg')}" width="540" height="1174" alt="A repair ticket in Bench: ticket number JL-104 with its QR code, the customer, the promised date, buttons to move the ticket on the repair board, and dated photos of the ring.">
<figcaption>A ticket in Bench (sample shop)</figcaption>
</figure>
</section>

<h2 id="templates">Free printable jewelry repair templates</h2>
<p>Still on paper? Print these free templates. They follow the same steps as Bench, from take-in to pickup,
with blank number lines for your own ticket numbers and blank amount fields.</p>
<div class="tickets">
{cards}
</div>

<h2>What Bench does</h2>
<ol class="steps">
<li data-n="01"><h3>Take in at the counter</h3><p>Pick the customer, then add one or more items: type, metal and karat, hallmark, stones and their condition, ring size, engraving and the work from your list of services.</p></li>
<li data-n="02"><h3>Photos and signature</h3><p>Front, back, hallmark and damage photos, each stamped with the date and time. The customer signs on screen to accept your terms and the recorded condition.</p></li>
<li data-n="03"><h3>Receipt and envelope label</h3><p>Print with AirPrint or share as PDF: a claim receipt for the customer and an envelope label for the shop, both with the ticket number as a QR code.</p></li>
<li data-n="04"><h3>Repair board</h3><p>Received, Waiting for approval, At the bench, Sent out, Ready, Collected. Overdue promised dates stand out. Record a changed estimate and how the customer approved it.</p></li>
<li data-n="05"><h3>Pickup</h3><p>Send a pickup message from the share sheet, record the payment you received, take the pickup signature and close the ticket. Unclaimed tickets stand out.</p></li>
<li data-n="06"><h3>Find and back up</h3><p>Search by customer, phone, ticket number or item, and see each customer's history. Save every record and photo as one backup file.</p></li>
</ol>

<div class="card" style="display:flex;flex-wrap:wrap;gap:18px 28px;align-items:center">
<img src="{link('assets/app-label.jpg')}" width="540" height="270" style="flex:0 1 360px;border-radius:10px;border:1px solid var(--rule)" alt="The top of a Bench envelope label: shop copy, ticket number JL-104, the customer, the promised date and a QR code.">
<div style="flex:1 1 260px">
<h3 style="margin-top:0">Scan the envelope, open the ticket</h3>
<p class="muted" style="margin:0">Every receipt and envelope label carries the ticket number as a QR code.
Scan it with the iPhone camera in Bench to open that ticket, or type the number.</p>
</div>
</div>

<h2>Your records stay on your iPhone</h2>
<p>Bench has no account and collects no data. Tickets, customers and photos stay on your iPhone, and backups are
files that you keep. Read the <a href="{link('privacy/')}">privacy policy</a>, or get help on the
<a href="{link('support/')}">support page</a>.</p>"""
    return page("", "Bench: Jewelry Repair Tickets for iPhone",
                "Take in jewelry repairs on iPhone with dated photos and a signature, print claim receipts and "
                "envelope labels with QR codes. Free printable templates.",
                body, current=None)


def support():
    body = f"""<h1>Support</h1>
<p class="lead">Help for {esc(APP_NAME)}. Email <a href="mailto:{CONTACT}">{CONTACT}</a> if your question is not here.</p>
<div class="qa">
<h2>How do I set up my shop?</h2>
<p>On first launch, enter your shop name, phone and address, a ticket number prefix, the take-in terms that print on
every claim receipt, and your list of usual services. You can change all of it later: tap the shop button at the top
left of the repair board to open <strong>Shop settings</strong>.</p>

<h2>How do I take in a repair?</h2>
<p>Tap <strong>Take in</strong> on the repair board. Pick or add the customer, add each item with its photos and the
work requested, then ask the customer to sign. Bench gives the ticket its number. A take-in that you discard does not
use a free ticket.</p>

<h2>How do I print the claim receipt or the envelope label?</h2>
<p>Open the ticket and tap the print button at the top right. Choose <strong>Claim receipt</strong> (US Letter) or
<strong>Envelope label</strong> (4 × 6 in), then tap <strong>Print</strong> for AirPrint or <strong>Share</strong>
to save or send the PDF.</p>

<h2>How do I open a ticket from its QR code?</h2>
<p>Tap the scan button at the top right of the repair board and point the camera at the QR code on a receipt or an
envelope label. You can also type the ticket number.</p>

<h2>How do I back up and restore?</h2>
<p>Open <strong>Shop settings</strong> and tap <strong>Create backup file</strong>. Save the file to Files or send it
with AirDrop. One file holds your shop details and take-in terms, your list of services, and every ticket, customer
and photo.</p>
<p>On an iPhone that is already set up, open <strong>Shop settings</strong>, tap <strong>Restore from backup</strong>
and choose the file. After you confirm, the backup replaces every record on this iPhone, including the shop details
and terms.</p>
<p>After a new install or a reinstall, you do not need to set up the shop first. On the first screen,
<strong>Welcome to Bench</strong>, tap <strong>Restore from a backup file</strong> and choose the file.</p>

<h2>How do I move Bench to a new iPhone?</h2>
<ol>
<li>On the old iPhone, create a backup file and save it to Files (for example iCloud Drive) or send it with AirDrop.</li>
<li>On the new iPhone, install and open Bench. On the first screen, <strong>Welcome to Bench</strong>, tap
<strong>Restore from a backup file</strong> and choose the file. You do not need to enter your shop first.</li>
<li>If you bought Bench Unlimited, tap <strong>Restore Purchases</strong> on the new iPhone.</li>
</ol>

<h2>How do I restore my purchase?</h2>
<p>Open <strong>Shop settings</strong> and tap <strong>Restore Purchases</strong>. The paywall also has a
<strong>Restore Purchases</strong> button. Use the same Apple Account that made the purchase.</p>

<h2>What happens after the three free tickets?</h2>
<p>You can still open, finish, collect, print and export every ticket you have. Only a new take-in asks for
Bench Unlimited, a one-time in-app purchase.</p>

<h2>How do I print the free paper templates?</h2>
<p>Open a template page:</p>
<ul>
{template_list()}
</ul>
<p>Download the PDF, or tap <strong>Print this page</strong>. Print at <strong>Actual size (100%)</strong> on US Letter paper.
On A4 paper, choose <strong>Fit to page</strong>.</p>

<h2>Contact</h2>
<div class="card">
<p style="margin-top:0">Email <a href="mailto:{CONTACT}">{CONTACT}</a>. Tell us your iPhone model, your iOS version and the steps that cause the problem.</p>
<p style="margin-bottom:0" class="muted">Please do not send customer names, customer photos or backup files.</p>
</div>
</div>"""
    return page("support/", "Bench support: Jewelry Repair Tickets app",
                "Help for the Bench jewelry repair ticket app: backup and restore, moving to a new iPhone, "
                "Restore Purchases, printing receipts, labels and templates.",
                body, current="support")


def privacy():
    body = f"""<h1>Privacy policy</h1>
<p class="muted">Updated {PRIVACY_UPDATED}.</p>
<div class="qa">
<h2>The app</h2>
<p>{esc(APP_NAME)} collects no data. It has no account, no advertising and no analytics. The developer does not
receive your records.</p>
<p>Your shop details, customers, tickets, photos and signatures stay on your iPhone. Apple device backups (iCloud
or a computer) can include them, as your device settings decide.</p>

<h2>Camera and photos</h2>
<p>Bench uses the camera only when you photograph a piece or scan the QR code on a ticket. You can add photos at
take-in, or later when you edit an item on a ticket that is not collected. You can also choose photos with the system
photo picker; Bench reads the capture date in the photo file to stamp it on the photo. The photos stay in Bench on
your iPhone.</p>

<h2>Files and messages you share</h2>
<p>A backup is one file that you create and keep. You choose where receipts, labels, pickup messages and backup files
go: AirPrint, Files, AirDrop, Mail, Messages or another app. After that, the place you chose keeps them.</p>
<p>To remove the records from your iPhone, delete the app. Delete any backup files you saved separately.</p>

<h2>Purchases</h2>
<p>Apple processes purchases. The developer does not receive your payment details.</p>

<h2>This website</h2>
<p>This site sets no cookies and has no analytics, and it loads no outside scripts or fonts. GitHub Pages hosts it;
GitHub can keep standard server logs, as the GitHub Privacy Statement describes.</p>
<p>The App Store links on this site carry a campaign name, so Apple's App Analytics can show the developer how many
downloads came from each page, as totals.</p>

<h2>Questions</h2>
<p>Email <a href="mailto:{CONTACT}">{CONTACT}</a>. Please do not send customer records.</p>
</div>"""
    return page("privacy/", "Bench privacy policy",
                "Bench collects no data. Records and photos stay on your iPhone, backups are files you control, "
                "and Apple processes purchases. This site sets no cookies.",
                body, current="privacy", updated=PRIVACY_UPDATED)


def not_found():
    body = f"""<p class="kicker">No. 404</p>
<h1>We cannot find that page</h1>
<p class="lead">The page moved or never existed. Try one of these:</p>
<ul>
<li><a href="{link()}">Bench home</a></li>
{template_list()}
<li><a href="{link('support/')}">Support</a></li>
</ul>"""
    page("404.html", "Page not found · Bench", "This page does not exist on the Bench site.", body, noindex=True)


def main():
    urls = [home()]
    urls += [template_page(t) for t in TEMPLATES]
    urls += [support(), privacy()]
    not_found()
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{esc(u)}</loc><lastmod>{d}</lastmod></url>" for u, d in urls]
    sitemap.append("</urlset>")
    write("sitemap.xml", "\n".join(sitemap) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n")
    write("favicon.svg", FAVICON)
    write(".nojekyll", "")
    print(f"built {len(urls)} pages and 404.html")
    if "--no-pdf" not in sys.argv:
        sys.path.insert(0, ROOT)
        import make_pdfs
        make_pdfs.main([t["slug"] for t in TEMPLATES])


if __name__ == "__main__":
    main()
