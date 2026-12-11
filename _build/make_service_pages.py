"""Generate the service pages from index.html.

The design lives in index.html only. Each service page is a copy of it with:
  - its own title, description, canonical, share tags and structured data
  - its own headline ("<service> in Dubai, in <rotating language>.") and intro line
  - one extra section (#detail) in the page's own design language: crawlable copy,
    the service's photograph, a visible FAQ and links to the other services

Run from anywhere after changing index.html:   python _build/make_service_pages.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://askissam.com"
WA = "https://wa.me/96872738685"

LANG_NAMES = ["Arabic", "English", "Balochi", "Spanish", "French", "German", "Italian",
              "Portuguese", "Russian", "Catalan", "Chinese", "Hindi"]
GCC = [{"@type": "City", "name": "Dubai"}] + [{"@type": "Country", "name": c} for c in
       ["United Arab Emirates", "Saudi Arabia", "Qatar", "Kuwait", "Bahrain", "Oman"]]
DUBAI = [{"@type": "City", "name": "Dubai"}, {"@type": "Country", "name": "United Arab Emirates"}]

SERVICES = [
    {
        "slug": "company-setup", "label": "Company setup",
        "title": "Company Setup in Dubai and the GCC | Issam Albalushi",
        "desc": "Set up a company in Dubai or anywhere in the GCC, step by step: the right licence, mainland or free zone, the paperwork and the bank. Handled in your language by Issam Albalushi.",
        "h1": ("Company setup", "in Dubai, in"),
        "sub": "The right licence first, then every step to an open company, explained in your language. Dubai first, then the whole GCC.",
        "wa": "Hi Issam, I want to set up a company in Dubai.",
        "name": "Company setup in Dubai and the GCC", "type": "Business setup services", "area": GCC,
        "t2": ("Your company,", "Step by step"),
        "p": ["Opening a company in Dubai starts with one decision that shapes everything after it: which licence, and whether it sits on the mainland or in a free zone. I help you make that choice for what you actually plan to do, then take you through each step to a working company.",
              "You deal with one person who speaks your language, not a chain of agents. I tell you what each step needs before it is due, and I am there when a meeting or an office needs an interpreter."],
        "list_t": "What I take care of",
        "list": ["Choosing the licence", "Mainland or free zone", "Name and approvals", "Documents and translations", "Office and visas", "Bank account meetings"],
        "photo": "sv-business-bay.webp", "place": "Business Bay, Dubai", "credit": "Photo: wilhelmtittes, CC BY 3.0",
        "faq": [
            ("Mainland or free zone: which is right for me?", "It depends on what you sell, who your customers are and where you need to work. Tell me about your plan on WhatsApp and I will explain the options that fit it, in your language, before you commit to anything."),
            ("Can you help outside Dubai?", "Yes. Dubai is where I start, and I work across the GCC. Tell me the country and the activity and I will tell you honestly how I can help."),
            ("Do I need to speak Arabic or English?", "No. I work in twelve languages, so you can ask every question in yours and get the answers in yours."),
            ("How much does it cost?", "Licence and government fees depend on the activity and the jurisdiction. Message me with your plan and I will give you a clear picture of the costs before anything starts."),
        ],
    },
    {
        "slug": "pro-visas", "label": "PRO & visas",
        "title": "PRO Services and Visas in Dubai | Issam Albalushi",
        "desc": "PRO services in Dubai: residence visas, trade licence renewals, approvals and paperwork followed up for you, with Issam Albalushi at every appointment, in your language.",
        "h1": ("PRO & visas", "in Dubai, in"),
        "sub": "Visas, renewals, approvals and paperwork, followed up for you, with me at every appointment. In your language.",
        "wa": "Hi Issam, I need help with a visa in Dubai.",
        "name": "PRO services and visas in Dubai", "type": "PRO and visa services", "area": DUBAI,
        "t2": ("The paperwork,", "Followed up"),
        "p": ["Government paperwork in Dubai is a sequence: one approval unlocks the next, and a missing stamp can stop everything. I handle the sequence for you, keep track of what is due, and follow each file until it is done.",
              "When an appointment needs you there in person, I come with you and interpret, so nothing is lost between the counter and you."],
        "list_t": "What I follow up",
        "list": ["Residence visas", "Family visas", "Trade licence renewals", "Approvals and permits", "Document attestation", "Appointments, interpreted"],
        "photo": "sv-airport.webp", "place": "Dubai International Airport", "credit": "Photo: Kgbo, CC BY-SA 4.0",
        "faq": [
            ("Can you renew my trade licence?", "Yes. Send me your current licence on WhatsApp and I will tell you what the renewal needs and follow it through."),
            ("Do you come to the appointments?", "Yes. I come with you to every appointment and interpret, so you understand each step and every question asked."),
            ("Can you help with visas for my family?", "Tell me who needs a visa and what your own status is, and I will explain the steps and documents, then follow the application for you."),
            ("How long does it take?", "It depends on the visa or approval and on the offices involved. I give you a realistic timeline when we start and keep you updated as it moves."),
        ],
    },
    {
        "slug": "translation", "label": "Translation",
        "title": "Certified Translation in Dubai | Issam Albalushi",
        "desc": "Certified translation of contracts, certificates and official documents in Dubai, in and out of Arabic and eleven more languages. Handled directly by Issam Albalushi.",
        "h1": ("Translation", "in Dubai, in"),
        "sub": "Contracts and certificates, certified, in and out of Arabic, and eleven more languages. One person on your documents, start to finish.",
        "wa": "Hi Issam, I need a certified translation in Dubai.",
        "name": "Certified translation in Dubai", "type": "Certified document translation", "area": DUBAI,
        "t2": ("Documents that", "Hold up"),
        "p": ["A trade licence, a marriage or birth certificate, a court paper, a contract, a diploma: in Dubai these usually have to move between Arabic and another language, and the translation has to hold up at the counter where you hand it in.",
              "I translate the document, certify it, and tell you plainly what else it needs, such as attestation or a notary, before you make the trip. Because I also interpret and set up companies, I read these papers in context, not just word for word."],
        "list_t": "What I translate most",
        "list": ["Contracts", "Birth and marriage certificates", "Degrees and diplomas", "Trade licences", "Powers of attorney", "Court papers"],
        "photo": "sv-museum-future.webp", "place": "Museum of the Future, Dubai", "credit": "Photo: EditQ, CC0",
        "faq": [
            ("Do you provide certified translations for official use in the UAE?", "Yes. I translate contracts, certificates and official documents and certify them. Tell me which authority or office the translation is for and I will make sure it is done to their requirement."),
            ("Which languages do you translate?", "Arabic and English first, and in and out of Spanish, French, German, Italian, Portuguese, Russian, Catalan, Chinese and Hindi. Arabic is my native language."),
            ("How much does a certified translation cost?", "It depends on the document, its length and whether it needs certification or attestation. Send me a photo or scan on WhatsApp and I will give you a clear price before any work starts."),
            ("How quickly can it be done?", "Most documents are turned around quickly. If yours is urgent, say so when you message me and I will tell you honestly whether I can meet your deadline."),
        ],
    },
    {
        "slug": "interpreting", "label": "Interpreting",
        "title": "Interpreter in Dubai for Meetings, Negotiations and Courts | Issam Albalushi",
        "desc": "An interpreter in Dubai for meetings, negotiations, site visits and courts, in both directions, in twelve languages. Nine years in the room, from ministries to Porsche.",
        "h1": ("Interpreting", "in Dubai, in"),
        "sub": "Meetings, negotiations and courts, in both directions. Nine years in the room, from ministries to the courts.",
        "wa": "Hi Issam, I need an interpreter in Dubai.",
        "name": "Interpreting in Dubai", "type": "Interpreting", "area": GCC,
        "t2": ("In the room,", "Both ways"),
        "p": ["A meeting goes well when both sides forget there is an interpreter. I sit with you through meetings, negotiations, site visits and hearings and carry every word across, in both directions, including the tone and what is left unsaid.",
              "I have done this for nine years: for Oman's Ministry of Foreign Affairs, police and military missions, the courts, Porsche and the international sports media. You book me directly, not through an agency."],
        "list_t": "Where I interpret",
        "list": ["Business meetings", "Negotiations", "Court hearings", "Government appointments", "Site visits", "Media and interviews"],
        "photo": "sv-future-forum.webp", "place": "Conference hall, Dubai", "credit": "Photo: Fuzheado, CC0",
        "faq": [
            ("Which languages do you interpret?", "Arabic, English, Balochi, Spanish, French, German, Italian, Portuguese, Russian, Catalan, Chinese and Hindi. Arabic, English and Balochi at native level."),
            ("Can you interpret in court?", "Yes, courts are part of my work. Tell me the date, the court and the languages involved and I will confirm whether I can be there."),
            ("How far ahead should I book?", "As early as you can, especially for a full day. For something tomorrow, message me anyway and I will tell you straight away if I am free."),
            ("Can you also translate the documents for the meeting?", "Yes. I can translate and certify the papers before the meeting and interpret on the day, so one person knows the whole file."),
        ],
    },
    {
        "slug": "lawyers", "label": "Lawyers",
        "title": "Lawyers in Dubai, With an Interpreter at Your Side | Issam Albalushi",
        "desc": "An introduction to a Dubai lawyer Issam Albalushi trusts, with Issam interpreting every word of every meeting in your language. For contracts, disputes, companies and family matters.",
        "h1": ("Lawyers", "in Dubai, in"),
        "sub": "A lawyer I trust, and I interpret every word, so you understand your own case. In your language.",
        "wa": "Hi Issam, I need a lawyer in Dubai.",
        "name": "Lawyer introductions and legal interpreting in Dubai", "type": "Lawyer introductions and legal interpreting", "area": DUBAI,
        "t2": ("A lawyer", "I trust"),
        "p": ["Legal matters are where language matters most. I introduce you to a lawyer I have worked with and trust for your kind of case, then sit in the meetings and interpret every word, so the advice you get is advice you actually understand.",
              "I am not a lawyer and I do not give legal advice. What I give you is the right introduction and a clear voice in the room, in your language, from the first call to the signed paper."],
        "list_t": "Matters I help with",
        "list": ["Contracts", "Company matters", "Disputes", "Property and tenancy", "Family matters", "Court hearings, interpreted"],
        "photo": "sv-emirates-towers.webp", "place": "DIFC and Emirates Towers, Dubai", "credit": "Photo: Jackardsiffant, CC BY 3.0",
        "faq": [
            ("Are you a lawyer?", "No. I introduce you to a lawyer I trust for your matter and interpret between you, so you can work with them in your own language."),
            ("How do you choose the lawyer?", "From the lawyers I have worked with, by the kind of matter you have. Tell me what it is about and I will tell you who I would go to myself."),
            ("Can you translate the legal documents too?", "Yes. I can translate and certify contracts, filings and judgments, and interpret at the meetings and hearings that follow."),
        ],
    },
    {
        "slug": "property", "label": "Property",
        "title": "Buy or Rent Property in Dubai, in Your Language | Issam Albalushi",
        "desc": "Buying or renting property in Dubai: an agent Issam Albalushi trusts, and every line of the contract explained in your language before you sign.",
        "h1": ("Property", "in Dubai, in"),
        "sub": "An agent I trust, and every line of the contract explained in your language before you sign.",
        "wa": "Hi Issam, I am looking for property in Dubai.",
        "name": "Property in Dubai, explained in your language", "type": "Property agent introductions and contract translation", "area": DUBAI,
        "t2": ("Every line", "Explained"),
        "p": ["Whether you are renting an apartment or buying one, the risk is in what you do not understand: a clause, a fee, a condition in the contract. I introduce you to an agent I trust and go through every line with you, in your language, before anything is signed.",
              "I am not an estate agent. I am the person on your side who makes sure you know exactly what you are agreeing to, and I interpret at viewings, meetings and the signing."],
        "list_t": "Where I help",
        "list": ["Renting an apartment", "Buying a home", "Investment property", "Tenancy contracts", "Viewings, interpreted", "Contract translation"],
        "photo": "sv-marina.webp", "place": "Dubai Marina", "credit": "Photo: Francisco Anzola, CC BY 2.0",
        "faq": [
            ("Are you an estate agent?", "No. I introduce you to an agent I trust and stay on your side, translating and explaining everything so you can decide with confidence."),
            ("Can you translate a tenancy or sale contract?", "Yes. Send it to me and I will translate it and walk you through every clause before you sign."),
            ("Can you help if I am not in Dubai yet?", "Yes. Message me on WhatsApp and we can start from wherever you are. I can be your voice at viewings and meetings here."),
        ],
    },
]

WA_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.5-.3Z"/></svg>')

# The new section's styles: the page's own tokens, unit (--u), title and pill classes.
DETAIL_CSS = """<style id="detail-css">
  /* service detail (generated by _build/make_service_pages.py): the page's own dome, title, highlight and pills, on paper */
  :root { --dt-bg: #fffdf9; }
  :root[data-look="day"][data-ground="dt"], :root[data-look="day"][data-ground="dt"] body { background: var(--dt-bg); }
  .detail { position: relative; z-index: 1; padding: calc(120 * var(--u)) calc(56 * var(--u)) calc(110 * var(--u)); background: var(--dt-bg); color: var(--ink); overflow: hidden; }
  .detail > .cap { --cap-bg: var(--sky); }
  .about > .cap { --cap-bg: var(--dt-bg); }
  .dt-in { max-width: calc(1180 * var(--u)); margin: 0 auto; }
  .dt-head, .dt-block > small { display: block; font-size: max(11px, calc(11.5 * var(--u))); letter-spacing: .2em; font-weight: 700; text-transform: uppercase; }
  .dt-title { margin-top: calc(14 * var(--u)); font-size: max(11px, calc(92 * var(--u))); }
  .dt-grid { display: grid; grid-template-columns: minmax(0, 1fr) calc(440 * var(--u)); gap: calc(64 * var(--u)); align-items: start; margin-top: calc(44 * var(--u)); }
  .dt-sub { max-width: calc(620 * var(--u)); font-size: max(11px, calc(19 * var(--u))); line-height: 1.55; font-weight: 500; color: rgba(18,21,24,.84); }
  .dt-sub + .dt-sub { margin-top: calc(18 * var(--u)); }
  .dt-block { margin-top: calc(40 * var(--u)); }
  .dt-text, .dt-media, .dt-block { min-width: 0; }
  .dt-block .ab-list { margin-top: calc(14 * var(--u)); }
  .dt-ph { aspect-ratio: 4 / 5; border-radius: calc(24 * var(--u)); background: #d9d2c4 center / cover no-repeat; box-shadow: 0 calc(30 * var(--u)) calc(60 * var(--u)) rgba(24,34,44,.22); }
  .dt-credit { margin-top: calc(10 * var(--u)); font-size: max(11px, calc(11.5 * var(--u))); color: rgba(18,21,24,.55); }
  .dt-faq { margin-top: calc(14 * var(--u)); max-width: calc(900 * var(--u)); border-top: 1.5px solid rgba(18,21,24,.14); }
  .dt-faq details { border-bottom: 1.5px solid rgba(18,21,24,.14); }
  .dt-faq summary { cursor: pointer; list-style: none; position: relative; padding: calc(22 * var(--u)) calc(48 * var(--u)) calc(22 * var(--u)) 0; font-family: var(--display); font-weight: 800; font-size: max(15px, calc(22 * var(--u))); line-height: 1.25; transition: color .2s; }
  .dt-faq summary:hover { color: var(--sun); }
  .dt-faq summary::-webkit-details-marker { display: none; }
  .dt-faq summary::after { content: "+"; position: absolute; right: 0; top: 50%; transform: translateY(-50%); font-family: var(--body); font-weight: 500; font-size: max(20px, calc(30 * var(--u))); color: var(--sun); }
  .dt-faq details[open] summary::after { content: "\\2212"; }
  .dt-faq .ans { padding: 0 calc(48 * var(--u)) calc(24 * var(--u)) 0; font-size: max(14px, calc(17 * var(--u))); line-height: 1.6; color: rgba(18,21,24,.84); }
  .dt-more .ab-list li { transition: border-color .2s, color .2s; }
  .dt-more .ab-list li:hover { border-color: var(--sun); color: var(--sun); }
  .dt-end { margin-top: calc(48 * var(--u)); display: flex; flex-wrap: wrap; align-items: center; gap: calc(22 * var(--u)); }
  .dt-go { height: calc(58 * var(--u)); padding: 0 calc(28 * var(--u)) 0 calc(22 * var(--u)); font-size: max(11px, calc(16.5 * var(--u))); background: var(--sun); color: var(--on-accent); box-shadow: 0 calc(14 * var(--u)) calc(40 * var(--u)) rgba(var(--glow),.35); }
  @media (max-width: 1023px), (orientation: portrait) and (max-width: 1100px) {
    .detail { padding: calc(84 * var(--u)) calc(20 * var(--u)) calc(64 * var(--u)); }
    .dt-title { font-size: max(11px, calc(40 * var(--u))); }
    .dt-title .ln { white-space: normal; }
    .dt-grid { grid-template-columns: minmax(0, 1fr); gap: calc(28 * var(--u)); }
    .dt-ph { aspect-ratio: 4 / 3; }
    .dt-sub { font-size: max(15px, calc(16 * var(--u))); }
  }
</style>
"""


# Headline fit. The home headline's widest line ("the Gulf, in") measures 642 at font-size 100px in
# Kufam 900 uppercase, and on upright phones the joined line "Business in the Gulf, in" measures 1304.
# A service headline that is wider is scaled down by exactly that ratio, so it fills the same space.
# Widths measured in the browser the same way (font-size 100px). Re-measure if you change a headline.
H1_WIDTHS = {  # slug: (widest of its two lines, both lines joined)
    "company-setup": (872, 1513), "pro-visas": (640, 1282), "translation": (738, 1380),
    "interpreting": (758, 1400), "lawyers": (620, 1149), "property": (620, 1203),
}


def h1_fit_css(slug):
    line, joined = H1_WIDTHS[slug]
    kd = min(1.0, 642 / line * 0.99)
    kp = min(1.0, 1304 / joined * 0.99)
    if kd >= 1 and kp >= 1:
        return ""
    return f"""<style id="h1-fit">
  /* this page's headline is longer than the home page's: scaled to fill the same width (see H1_WIDTHS) */
  h1 {{ font-size: max(11px, calc(98 * {kd:.3f} * var(--u))); }}
  @media (max-width: 1023px), (orientation: portrait) and (max-width: 1100px) {{ h1 {{ font-size: max(11px, calc(50 * {kd:.3f} * var(--u))); }} }}
  @media (orientation: portrait) and (max-width: 1100px) {{ h1 {{ font-size: max(11px, calc(26 * {kp:.3f} * var(--u))); }} }}
</style>
"""


def e(s):
    """Escape text for HTML."""
    return html.escape(s, quote=True)


def wa_link(text):
    from urllib.parse import quote
    return f"{WA}?text={quote(text)}"


def detail_section(s):
    others = [o for o in SERVICES if o["slug"] != s["slug"]]
    paras = "\n".join(f'          <p class="dt-sub">{e(p)}</p>' for p in s["p"])
    items = "".join(f"<li>{e(i)}</li>" for i in s["list"])
    faq = "\n".join(f'        <details{" open" if k == 0 else ""}><summary>{e(q)}</summary><div class="ans">{e(a)}</div></details>'
                    for k, (q, a) in enumerate(s["faq"]))
    more = "".join(f'<li><a href="/{o["slug"]}">{e(o["label"])}</a></li>' for o in others) + '<li><a href="/">Home</a></li>'
    plain, hl = s["t2"]
    return f'''<section class="detail" id="detail" aria-label="{e(s["label"])}">
  <div class="dt-in">
    <small class="dt-head">{e(s["label"])} in Dubai</small>
    <h2 class="svc-title dt-title"><span class="ln plain">{e(plain)}</span><span class="ln"><span class="hl"><i>{e(hl)}</i></span></span></h2>
    <div class="dt-grid">
      <div class="dt-text">
{paras}
        <div class="dt-block"><small>{e(s["list_t"])}</small><ul class="ab-list">{items}</ul></div>
      </div>
      <div class="dt-media">
        <div class="dt-ph" role="img" aria-label="{e(s["place"])}" style="background-image:url(assets/{s["photo"]})"></div>
        <p class="dt-credit">{e(s["place"])}. {e(s["credit"])}</p>
      </div>
    </div>
    <div class="dt-block"><small>Good to know</small>
      <div class="dt-faq">
{faq}
      </div>
    </div>
    <div class="dt-block dt-more"><small>More I handle</small><ul class="ab-list">{more}</ul></div>
    <div class="dt-end"><a class="wa dt-go" href="{e(wa_link(s["wa"]))}" target="_blank" rel="noopener" data-roll data-magnet>{WA_ICON}<span class="lbl">Message me on WhatsApp</span></a></div>
  </div>
</section>

'''


def jsonld(s):
    url = f"{SITE}/{s['slug']}"
    graph = [
        {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": s["title"], "description": s["desc"],
         "inLanguage": "en", "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{url}#service"},
         "breadcrumb": {"@id": f"{url}#breadcrumb"}, "primaryImageOfPage": f"{SITE}/assets/{s['photo']}",
         "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["#h1", "#detail .dt-sub"]}},
        {"@type": "Service", "@id": f"{url}#service", "name": s["name"], "serviceType": s["type"],
         "description": s["desc"], "url": url, "provider": {"@id": f"{SITE}/#business"},
         "areaServed": s["area"], "image": f"{SITE}/assets/{s['photo']}",
         "availableChannel": {"@type": "ServiceChannel", "serviceUrl": WA, "availableLanguage": LANG_NAMES}},
        {"@type": "BreadcrumbList", "@id": f"{url}#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": s["label"], "item": url}]},
        {"@type": "FAQPage", "@id": f"{url}#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faq"]]},
    ]
    body = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f'<script type="application/ld+json">\n{body}\n</script>'


def swap(doc, old, new, what):
    n = doc.count(old)
    if n != 1:
        raise SystemExit(f"{what}: expected 1 match in index.html, found {n}. Has index.html changed? Update the generator.")
    return doc.replace(old, new)


def build(src, s):
    url = f"{SITE}/{s['slug']}"
    d = src
    d = re.sub(r"<title>.*?</title>", f"<title>{e(s['title'])}</title>", d, count=1, flags=re.S)
    d = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + e(s["desc"]) + m.group(2), d, count=1)
    d = swap(d, '<link rel="canonical" href="https://askissam.com/">', f'<link rel="canonical" href="{url}">', "canonical")
    d = swap(d, '<meta property="og:url" content="https://askissam.com/">', f'<meta property="og:url" content="{url}">', "og:url")
    # the home page's language twins (/ and /ar) are not this page's: a service page has no Arabic copy yet
    d = swap(d, '<link rel="alternate" hreflang="en" href="https://askissam.com/">\n<link rel="alternate" hreflang="ar" href="https://askissam.com/ar">\n<link rel="alternate" hreflang="x-default" href="https://askissam.com/">\n', "", "hreflang")
    for prop in ("og:title", "og:image:alt"):
        d = re.sub(rf'(<meta property="{prop}" content=")[^"]*(")', lambda m: m.group(1) + e(s["title"]) + m.group(2), d, count=1)
    d = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + e(s["desc"]) + m.group(2), d, count=1)
    for name in ("twitter:title", "twitter:image:alt"):
        d = re.sub(rf'(<meta name="{name}" content=")[^"]*(")', lambda m: m.group(1) + e(s["title"]) + m.group(2), d, count=1)
    d = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + e(s["desc"]) + m.group(2), d, count=1)
    d, n = re.subn(r'<script type="application/ld\+json">.*?</script>', lambda m: jsonld(s), d, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("structured data block not found in index.html")
    d = swap(d, "</head>", DETAIL_CSS + h1_fit_css(s["slug"]) + "</head>", "</head>")
    # the brand goes home from a service page
    d = swap(d, '<a class="brand" href="#">', '<a class="brand" href="/">', "brand link")
    # headline and intro line, same structure as the home page
    l1, l2 = s["h1"]
    d = swap(d, '<h1 id="h1">Business in <br>the Gulf, in<br>', f'<h1 id="h1">{e(l1)} <br>{e(l2)}<br>', "headline")
    d = re.sub(r'(<p class="sub" id="sub">)[^<]*(</p>)', lambda m: m.group(1) + e(s["sub"]) + m.group(2), d, count=1)
    d = swap(d, f'id="cta" href="{WA}"', f'id="cta" href="{e(wa_link(s["wa"]))}"', "hero WhatsApp button")
    # the new section, between the services street and About
    d = swap(d, '<section class="about" id="about"', detail_section(s) + '<section class="about" id="about"', "about section")
    # register it with the page's section colours (stone, paper, ink, orange, ink)
    d = swap(d, "function skies() {", "const dtEl = document.getElementById('detail');\nfunction skies() {", "skies()")
    d = swap(d, "secs = [[abEl, 'ab'], [lgEl, 'lg'], [ftEl, 'ft']]", "secs = [[dtEl, 'dt'], [abEl, 'ab'], [lgEl, 'lg'], [ftEl, 'ft']]", "section list")
    d = swap(d, "tint.content = g === 'svc' ? SKY : INK;", "tint.content = g === 'svc' ? SKY : g === 'dt' ? '#fffdf9' : INK;", "theme colour")
    return d


def main():
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    for s in SERVICES:
        out = ROOT / f"{s['slug']}.html"
        out.write_text(build(src, s), encoding="utf-8", newline="\n")
        print(f"wrote {out.name}")


if __name__ == "__main__":
    main()
