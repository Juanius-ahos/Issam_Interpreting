"""Build ar.html, the Arabic home page (askissam.com/ar), from index.html.

The page is index.html itself, so it always carries the exact design and animations. This script only:
  - turns the page right to left and mirrors the hero, the services header and the footer pile;
  - replaces every visible word (HTML and the script's messages) with Arabic;
  - splits Arabic text by word, never by letter, so the animations never break the joined script;
  - gives the page its own title, description, canonical and structured data.

Run after any change to index.html:   python _build/make_arabic.py
Each replacement must match exactly the number of times given, or the build stops and names it.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
URL = "https://askissam.com/ar"
TITLE = "عصام البلوشي: أعمالك في الخليج، بلغتك"
DESC = ("تأسيس الشركات وخدمات المندوب والتأشيرات، والترجمة المعتمدة، والترجمة الفورية، "
        "ومحامون ووسطاء عقاريون أثق بهم. دبي أولاً، ثم كل دول الخليج.")
EN_TITLE = "Issam Albalushi: business in the Gulf, in your language"
EN_DESC = ("Company setup and PRO, certified translation, interpreting, and the lawyers and property agents I trust. "
           "Dubai first, then the whole GCC.")


def rep(d, old, new, n=1):
    c = d.count(old)
    if c != n:
        sys.exit(f"make_arabic: expected {n} x {old[:80]!r}, found {c}")
    return d.replace(old, new)


# ---------------------------------------------------------------- the Arabic layer: mirror and letterforms
RTL_CSS = """<style id="rtl">
  /* ---------- Arabic: the page reads right to left (built by _build/make_arabic.py) ---------- */
  /* Arabic letters join: no tracking anywhere, or the words fall apart */
  html[lang="ar"] * { letter-spacing: 0 !important; }
  h1 { line-height: 1.12; }
  .svc-title { line-height: 1.12; }
  /* a service's two-line name stands taller in Arabic: a size smaller, so its line still clears the photo */
  .sv-panel .svc-title { font-size: max(11px, calc(54 * var(--u))); line-height: 1.04; }
  /* the services street still runs left to right (its scroll and swipe are measured that way); its words read right to left */
  .svc-track { direction: ltr; } .svc-track > * { direction: rtl; }
  .act .hint svg { transform: scaleX(-1); }
  .card .send { right: auto; left: calc(14 * var(--u)); transform-origin: 0 50%; }
  .reply { margin: calc(14 * var(--u)) auto 0 0; }
  .reply .who span { margin-left: 0; margin-right: auto; }
  .lg-tag em { margin-right: 0; margin-left: calc(4 * var(--u)); }
  .lg-ask { margin-left: 0; margin-right: calc(8 * var(--u)); }
  .lg-title .ln.plain { margin-right: 0; margin-left: .26em; }
  .ft-to { padding-right: 0; padding-left: calc(18 * var(--u)); border-right: 0; border-left: 1px solid rgba(18,21,24,.14); }
  .ft-base [lang="en"] { margin-right: calc(8 * var(--u)); font-family: var(--body); }
  .brand span[lang="en"] { font-family: var(--display); font-weight: 800; letter-spacing: .02em; }
  .ft-grid { grid-template-columns: 1.4fr 1.1fr 1fr; }
  /* the desktop hero, mirrored: the words on the right, Issam and the messages on the left */
  @media (min-width: 1024px) and (not ((orientation: portrait) and (max-width: 1100px))) {
    .copy, .route { left: auto; right: calc(56 * var(--u)); }
    /* the Arabic service names run longer: the six chips keep to the headline's column */
    .route .chips { gap: calc(5 * var(--u)); }
    .route .chip { padding: 0 calc(8 * var(--u)); font-size: max(11px, calc(12.5 * var(--u))); }
    .him { left: auto; right: 50%; }
    .inbox { right: auto; left: calc(56 * var(--u)); align-items: flex-start; }
    .msg[data-odd="1"] { margin-right: 0; margin-left: calc(34 * var(--u)); }
    .press { right: auto; left: calc(56 * var(--u)); }
    :root[data-look="day"] .scrim {
      background: linear-gradient(0deg, var(--sky) 0%, color-mix(in srgb, var(--sky) 80%, transparent) 9%, color-mix(in srgb, var(--sky) 0%, transparent) 30%),
                  linear-gradient(270deg, rgba(var(--shade),.9) 0%, rgba(var(--shade),.72) 32%, rgba(var(--shade),0) 54%),
                  linear-gradient(180deg, rgba(var(--shade),.6) 0%, rgba(var(--shade),0) 16%); }
    .svc-head { left: auto; right: calc(56 * var(--u)); }
    .svc-rail { right: auto; left: calc(56 * var(--u)); }
    .ft-pile { right: auto; left: calc(56 * var(--u)); transform-origin: 0 0; }
  }
  /* phones and upright tablets: the stacked hero mirrors by itself; only its fixed sides swap */
  @media (max-width: 1023px), (orientation: portrait) and (max-width: 1100px) {
    .him { margin-right: 0; margin-left: calc(-30 * var(--u)); }
    .inbox { margin: 0 calc(14 * var(--u)) calc(14 * var(--u)) 0; }
    .msg[data-odd="1"] { margin-left: 0; margin-right: calc(18 * var(--u)); }
    .ft-to { padding-left: calc(10 * var(--u)); }
  }
</style>
"""

# Arabic letters join, so anything the animations split by letter is split by word instead (same timing, whole words)
SPLIT_JS = """
// Arabic: a word is never cut into loose letters. Any split asked for by letter is made by word, and its words stand in for its letters
{ const make = SplitText.create.bind(SplitText), AR = /[\\u0600-\\u06FF]/;
  SplitText.create = (t, o = {}) => {
    const els = gsap.utils.toArray(t), txt = els.map(e => e.textContent).join('');
    // Latin cut into letters inside a right-to-left page would be laid out backwards: it keeps its own direction
    if (!AR.test(txt) && o.type && o.type.includes('chars')) els.forEach(e => { if (!e.closest('[dir="ltr"]')) e.dir = 'ltr'; });
    if (!AR.test(txt) || !o.type || !o.type.includes('chars')) return make(t, o);
    const s = make(t, { ...o, type: o.type.replace('chars', 'words'), mask: o.mask === 'chars' ? 'words' : o.mask });
    Object.defineProperty(s, 'chars', { value: s.words, configurable: true, writable: true });
    return s;
  }; }
"""

SVC_AR = {"setup": "تأسيس الشركات", "pro": "المندوب والتأشيرات", "trans": "الترجمة", "interp": "الترجمة الفورية",
          "law": "المحامون", "prop": "العقارات"}

GLOSS = {  # the hero's messages, glossed in Arabic
    "I want to open a company in Dubai.": ("أريد تأسيس شركة في دبي.", 2),
    "Looking for an apartment in Dubai. I need an agent I can trust.": ("أبحث عن شقة في دبي. أحتاج وكيلاً أثق به.", 1),
    "I need a lawyer for a contract.": ("أحتاج محامياً من أجل عقد.", 1),
    "I need my documents translated and certified.": ("أحتاج إلى ترجمة مستنداتي وتصديقها.", 1),
    "I need a residence visa.": ("أحتاج تأشيرة إقامة.", 1),
    "I am looking for a lawyer I can trust in Dubai.": ("أبحث عن محامٍ أثق به في دبي.", 1),
    "I want to buy an apartment in Dubai.": ("أريد شراء شقة في دبي.", 1),
    "I need an interpreter for a meeting.": ("أحتاج مترجماً فورياً لاجتماع.", 1),
}

SV_AR = {  # the six services on the street
    "setup": {"t": ["تأسيس", "*الشركات"], "d": "شركتك في دبي أو الخليج، خطوة بخطوة.",
              "rg": "لا مشكلة. نختار أولاً نوع الرخصة المناسب، ثم ننجزها خطوة بخطوة.",
              "place": "الخليج التجاري، دبي", "credit": "تصوير: wilhelmtittes، CC BY 3.0"},
    "pro": {"t": ["المندوب", "*والتأشيرات"], "d": "التأشيرات والموافقات والأوراق، أتابعها عنك.",
            "rg": "بالتأكيد. أتولى الإجراءات وأرافقك في كل موعد.",
            "place": "مطار دبي الدولي", "credit": "تصوير: Kgbo، CC BY-SA 4.0"},
    "trans": {"t": ["ترجمة", "*معتمدة"], "d": "العقود والشهادات، مترجمة ومعتمدة، من العربية وإليها.",
              "rg": "أرسلها إليّ، وسأتولى الترجمة المعتمدة.",
              "place": "متحف المستقبل، دبي", "credit": "تصوير: EditQ، CC0"},
    "interp": {"t": ["ترجمة", "*فورية"], "d": "الاجتماعات والمفاوضات والمحاكم، في الاتجاهين.",
               "place": "قاعة مؤتمرات، دبي", "credit": "تصوير: Fuzheado، CC0"},  # his reply is Arabic: its gloss stays English
    "law": {"t": ["*محامون", "أثق بهم"], "d": "محامٍ أثق به، وأترجم لك كل كلمة.",
            "rg": "سأعرّفك على محامٍ أثق به، وأترجم لك في الموعد.",
            "place": "مركز دبي المالي العالمي وأبراج الإمارات", "credit": "تصوير: Jackardsiffant، CC BY 3.0"},
    "prop": {"t": ["*العقارات", "في دبي"], "d": "وسيط أثق به، وكل بند في العقد مشروح لك.",
             "rg": "سأعرّفك على وسيط أثق به، وأترجم لك كل كلمة في العقد.",
             "place": "دبي مارينا", "credit": "تصوير: Francisco Anzola، CC BY 2.0"},
}


def wa(text):
    return "https://wa.me/96872738685?text=" + quote(text, safe="")


def build(d):
    # ------------------------------------------------ head
    d = rep(d, '<html lang="en">', '<html lang="ar" dir="rtl">')
    ld = re.search(r'<script type="application/ld\+json">.*?</script>', d, re.S).group(0)
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC, "inLanguage": "ar",
         "isPartOf": {"@id": "https://askissam.com/#website"}, "about": {"@id": "https://askissam.com/#issam"},
         "primaryImageOfPage": "https://askissam.com/assets/share-card.jpg",
         "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["#h1", "#sub"]}},
        {"@type": "Person", "@id": "https://askissam.com/#issam", "name": "Issam Albalushi",
         "alternateName": ["عصام البلوشي", "نينجا اللغات"], "url": "https://askissam.com/"},
    ]}
    d = d.replace(ld, '<script type="application/ld+json">\n' + json.dumps(graph, ensure_ascii=False, indent=2) + "\n</script>")
    d = rep(d, EN_TITLE, TITLE, 5)        # title, og:title, og:image:alt, twitter:title, twitter:image:alt
    d = rep(d, EN_DESC, DESC, 4)          # description, og:description, twitter:description, the hero's line under the headline
    d = rep(d, '<link rel="canonical" href="https://askissam.com/">', f'<link rel="canonical" href="{URL}">')
    d = rep(d, '<meta property="og:url" content="https://askissam.com/">', f'<meta property="og:url" content="{URL}">')
    d = rep(d, '<meta property="og:locale" content="en_US">',
            '<meta property="og:locale" content="ar_AE">\n<meta property="og:locale:alternate" content="en_US">')
    d = rep(d, "</head>", RTL_CSS + "</head>")

    # ------------------------------------------------ the hero
    d = rep(d, '<a class="brand" href="#"><b>ISSAM ALBALUSHI</b><span lang="ar">عصام البلوشي</span></a>',
            '<a class="brand" href="#"><b>عصام البلوشي</b><span lang="en">ISSAM ALBALUSHI</span></a>')
    d = rep(d, '<a href="#services" data-roll>Services</a><a href="#about" data-roll>About</a><a href="#about" data-roll>Press</a><a href="/ar" data-roll lang="ar" hreflang="ar">العربية</a>',
            '<a href="#services" data-roll>الخدمات</a><a href="#about" data-roll>من أنا</a><a href="#languages" data-roll>اللغات</a><a href="/" data-roll lang="en" hreflang="en">English</a>')
    d = rep(d, '<h1 id="h1">Business in <br>the Gulf, in<br>', '<h1 id="h1">أعمالك في <br>الخليج، بلغة<br>')
    d = rep(d, "Message me on WhatsApp", "راسلني على واتساب", 2)
    d = rep(d, "or tap a message to send it", "أو اضغط على رسالة لإرسالها")
    d = rep(d, "What I handle", "ما أتولاه", 5)  # three labels and two code comments
    for k in ("setup", "pro", "trans", "interp", "law", "prop"):
        pass
    for slug in ("company-setup", "pro-visas", "translation", "interpreting", "lawyers", "property"):
        d = rep(d, f' href="/{slug}"><span class="fill">', ' href="#services"><span class="fill">')
    for en, ar in [("Company setup", "تأسيس الشركات"), ("PRO &amp; visas", "المندوب والتأشيرات"), ("Translation", "الترجمة"),
                   ("Interpreting", "الترجمة الفورية"), ("Lawyers", "المحامون"), ("Property", "العقارات")]:
        d = rep(d, f'<span class="lbl">{en}</span>', f'<span class="lbl">{ar}</span>', 2)
    d = rep(d, 'aria-label="Example messages, tap one to send it on WhatsApp"', 'aria-label="رسائل أمثلة، اضغط على واحدة لإرسالها عبر واتساب"')
    d = rep(d, '<img class="him" src="assets/issam-cut-tight.webp" alt="Issam Albalushi">', '<img class="him" src="assets/issam-cut-tight.webp" alt="عصام البلوشي">')
    d = rep(d, '<small>Seen in</small><span id="press">Arriyadiyah · Al Shabiba FM · SBC</span>',
            '<small>ظهرتُ في</small><span id="press">الرياضية · إذاعة الشبيبة · SBC</span>')
    d = rep(d, 'aria-label="Downtown Dubai and Sheikh Zayed Road at night, Burj Khalifa on the skyline"',
            'aria-label="وسط مدينة دبي وشارع الشيخ زايد ليلاً، وبرج خليفة في الأفق"')

    # ------------------------------------------------ what I handle
    d = rep(d, '<span class="ln plain">What I</span><span class="ln"><span class="hl"><i>Handle</i></span></span>',
            '<span class="ln plain">هذا ما</span><span class="ln"><span class="hl"><i>أتولاه</i></span></span>')
    d = rep(d, "Each of these starts with one WhatsApp message, in your language.", "كل واحدة منها تبدأ برسالة واتساب واحدة، بلغتك.")
    d = rep(d, "<span>Keep scrolling</span>", "<span>تابع التمرير</span>")
    d = rep(d, '<span class="ln plain">One message</span><span class="ln"><span class="hl"><i>Starts it</i></span></span>',
            '<span class="ln plain">رسالة واحدة</span><span class="ln"><span class="hl"><i>تبدأ كل شيء</i></span></span>')
    d = rep(d, 'role="group" aria-label="Services"', 'role="group" aria-label="الخدمات"')

    # ------------------------------------------------ who I am
    d = rep(d, 'aria-label="Who I am"', 'aria-label="من أنا"')
    d = rep(d, '<small class="ab-head">Who I am</small>', '<small class="ab-head">من أنا</small>')
    d = rep(d, 'data-g="Could you introduce yourself?"', 'data-g="هل يمكنك أن تعرّف بنفسك؟"')
    d = rep(d, '<span class="ln plain">They call me the</span><span class="ln"><span class="hl"><i>Languages Ninja</i></span></span>',
            '<span class="ln plain">يلقّبونني</span><span class="ln"><span class="hl"><i>نينجا اللغات</i></span></span>')
    d = rep(d, "A name the regional press gave me. Twelve languages, used to bring people together and earn their trust.",
            "لقبٌ أطلقته عليّ الصحافة في المنطقة. اثنتا عشرة لغة، أستخدمها لأقرّب بين الناس وأكسب ثقتهم.")
    d = rep(d, "<small>Nine years in the room</small>", "<small>تسع سنوات في قاعات الاجتماعات</small>")
    d = rep(d, "<li>Oman’s Ministry of Foreign Affairs</li><li>Police and military missions</li><li>Courts</li><li>Porsche</li><li>International sports media</li>",
            "<li>وزارة الخارجية العُمانية</li><li>بعثات الشرطة والجيش</li><li>المحاكم</li><li>بورشه</li><li>الإعلام الرياضي الدولي</li>")
    d = rep(d, "<b>A person, not an agency.</b><span class=\"ab-more\">You work with me directly. References on request.</span>",
            "<b>شخص، لا وكالة.</b><span class=\"ab-more\">تتعامل معي مباشرة. المراجع متاحة عند الطلب.</span>")
    d = rep(d, "https://wa.me/96872738685?text=Hi%20Issam%2C%20could%20you%20share%20some%20references%3F",
            wa("مرحباً عصام، هل يمكنك مشاركة بعض المراجع؟"))
    d = rep(d, '<span class="lbl">Ask me for references</span>', '<span class="lbl">اطلب مني مراجع</span>')
    d = rep(d, 'aria-label="Issam Albalushi in a TV interview"', 'aria-label="عصام البلوشي في مقابلة تلفزيونية"')
    d = rep(d, 'aria-label="Issam Albalushi, arms crossed, in a purple massar"', 'aria-label="عصام البلوشي عاقداً ذراعيه، بمصرّ بنفسجي"')
    d = rep(d, 'aria-label="Issam Albalushi in a white dishdasha and an Oman scarf, at night"', 'aria-label="عصام البلوشي بدشداشة بيضاء ووشاح عُماني، ليلاً"')
    d = rep(d, '<p>To have a <span class="ab-hl">unique</span> job, you have to be <span class="ab-hl">unique</span> yourself.</p><cite>Issam Albalushi</cite>',
            '<p>لكي تكون مهنتك <span class="ab-hl">فريدة</span>، عليك أن تكون أنت <span class="ab-hl">فريداً</span>.</p><cite>عصام البلوشي</cite>')

    # ------------------------------------------------ languages
    d = rep(d, 'aria-label="Languages"', 'aria-label="اللغات"')
    d = rep(d, "<small>Languages I work in</small>", "<small>اللغات التي أعمل بها</small>")
    d = rep(d, '<span class="ln plain">Twelve languages.</span><span class="ln"><span class="hl"><i>Pick yours</i></span></span>',
            '<span class="ln plain">اثنتا عشرة لغة.</span><span class="ln"><span class="hl"><i>اختر لغتك</i></span></span>')
    d = rep(d, "Native Arabic, plus eleven more, from boardroom fluency to conversational ease.",
            "العربية لغتي الأم، وإلى جانبها إحدى عشرة لغة، من طلاقة قاعات الاجتماعات إلى سهولة الحديث اليومي.")
    d = rep(d, 'aria-label="Pick your language"', 'aria-label="اختر لغتك"')
    d = rep(d, "<span>To Issam</span>", "<span>إلى عصام</span>", 2)
    d = rep(d, "<span>Send it in <bdi></bdi></span>", "<span>أرسلها باللغة <bdi></bdi></span>")

    # ------------------------------------------------ footer
    d = rep(d, 'aria-label="Contact"', 'aria-label="تواصل"')
    d = rep(d, "<small>Contact</small>", "<small>تواصل</small>")
    d = rep(d, '<span class="ln plain">Write to me in</span><span class="ln"><span class="hl"><i>English</i></span></span>',
            '<span class="ln plain">اكتب لي باللغة</span><span class="ln"><span class="hl"><i>العربية</i></span></span>')
    d = rep(d, "Type it here and it opens in WhatsApp, ready to send.", "اكتبها هنا وستُفتح في واتساب، جاهزة للإرسال.")
    d = rep(d, '<label class="vh" for="ftMsg">Your message to Issam</label>', '<label class="vh" for="ftMsg">رسالتك إلى عصام</label>')
    d = rep(d, 'value="Hi Issam, "', 'value="مرحباً عصام، "')
    d = rep(d, "<span>Send it in <bdi>English</bdi></span>", "<span>أرسلها باللغة <bdi>العربية</bdi></span>")
    d = rep(d, "<h3>Write</h3>", "<h3>راسلني</h3>")
    d = rep(d, '<small>WhatsApp</small><span class="lbl">+968 7273 8685</span>', '<small>واتساب</small><span class="lbl" dir="ltr">+968 7273 8685</span>')
    d = rep(d, '<small>Email</small><span class="lbl">info@premiuminterpreter.com</span>', '<small>البريد الإلكتروني</small><span class="lbl" dir="ltr">info@premiuminterpreter.com</span>')
    d = rep(d, "<h3>Follow</h3>", "<h3>تابعني</h3>")
    # the service pages are in English for now: the Arabic footer leaves that column out
    d, n = re.subn(r'    <div class="ft-col svcs">.*?</div>\n', "", d, flags=re.S)
    if n != 1:
        sys.exit("make_arabic: footer services column not found")
    d = rep(d, "<h3>On this page</h3>", "<h3>في هذه الصفحة</h3>")
    d = rep(d, 'data-to="services" data-roll>Services</a>', 'data-to="services" data-roll>الخدمات</a>')
    d = rep(d, 'data-to="about" data-roll>About</a>', 'data-to="about" data-roll>من أنا</a>')
    d = rep(d, 'data-to="languages" data-roll>Languages</a>', 'data-to="languages" data-roll>اللغات</a>')
    d = rep(d, '<span>&copy; 2026 Issam Albalushi<span lang="ar">عصام البلوشي</span></span>',
            '<span>&copy; 2026 عصام البلوشي<span lang="en">Issam Albalushi</span></span>')
    d = rep(d, "Photos: Sheikh Zayed Road from the Burj Khalifa by giggel, ", "الصور: شارع الشيخ زايد من برج خليفة، تصوير giggel، ")
    d = rep(d, ">Wikimedia Commons</a>, ", ">ويكيميديا كومنز</a>، ")
    d = rep(d, "CC BY 3.0</a>. Each service photo is credited on its card. This website was made by ",
            "CC BY 3.0</a>. صورة كل خدمة منسوبة إلى مصوّرها على بطاقتها. صمّم هذا الموقع ")
    d = rep(d, '<span class="lbl">Back to top</span>', '<span class="lbl">العودة إلى الأعلى</span>')

    # ------------------------------------------------ the script's words
    d = rep(d, "gsap.registerPlugin(SplitText, ScrambleTextPlugin, Flip, CustomEase, MotionPathPlugin, DrawSVGPlugin, ScrollTrigger);",
            "gsap.registerPlugin(SplitText, ScrambleTextPlugin, Flip, CustomEase, MotionPathPlugin, DrawSVGPlugin, ScrollTrigger);" + SPLIT_JS)
    for en, (ar, n) in GLOSS.items():
        d = rep(d, f"g: '{en}' }}", f"g: '{ar}', gl: 'ar' }}", n)
    d = rep(d, "g: 'I need an interpreter for a meeting tomorrow.' }", "g: 'I need an interpreter for a meeting tomorrow.', gl: 'en' }")
    d = rep(d, '`lang="${m.gl}" dir="rtl"`', '`lang="${m.gl}" dir="${m.gl === \'ar\' ? \'rtl\' : \'ltr\'}"`')
    d = rep(d, "lettersOf(m.gl ? 'abcdefghijklmnopqrstuvwxyz' : m.t)", "lettersOf(m.gl === 'ar' ? ABC.ar : m.gl ? 'abcdefghijklmnopqrstuvwxyz' : m.t)")
    d = rep(d, "const SVC = { setup: 'Company setup', pro: 'PRO & visas', trans: 'Translation', interp: 'Interpreting', law: 'Lawyers', prop: 'Property' };",
            "const SVC = " + json.dumps(SVC_AR, ensure_ascii=False) + ";")
    d = d.replace(">now<", ">الآن<")
    d = rep(d, "Tap to send ↗", "اضغط للإرسال ↖", 2)
    d = d.replace("'→ '", "'← '").replace("→ ${S.rg}", "← ${S.rg}")

    def sv_line(m):
        o = json.loads(m.group(1))
        o.update(SV_AR[o["s"]])
        return "  " + json.dumps(o, ensure_ascii=False) + ","
    d, n = re.subn(r"^  (\{\"s\": .*\}),$", sv_line, d, flags=re.M)
    if n != 6:
        sys.exit(f"make_arabic: expected 6 services, found {n}")

    d = rep(d, "const LV = { C2: 'native-level', C1: 'advanced', B2: 'upper-intermediate', B1: 'intermediate' };",
            "const LV = { C2: 'بمستوى اللغة الأم', C1: 'متقدم', B2: 'فوق المتوسط', B1: 'متوسط' };")
    d = rep(d, "const lgSay = i => LG[i].t || LG_EN;", "const lgSay = i => LG[i].t || LG_AR;")
    d = rep(d, "const lgSayL = i => LG[i].t ? LG[i].l : 'en';", "const lgSayL = i => LG[i].t ? LG[i].l : 'ar';")
    d = rep(d, "const lgGloss = i => '← ' + (LG[i].l === 'en' ? LG_AR : LG[i].t ? LG_EN : 'Send it in English or Balochi');",
            "const lgGloss = i => '← ' + (LG[i].l === 'ar' ? LG_EN : LG[i].t ? LG_AR : 'أرسلها بالعربية أو البلوشية');")
    d = rep(d, "g.lang = m.l === 'en' ? 'ar' : 'en'; g.dir = m.l === 'en' ? 'rtl' : 'ltr';",
            "g.lang = m.l === 'ar' ? 'en' : 'ar'; g.dir = m.l === 'ar' ? 'ltr' : 'rtl';", 2)
    d = rep(d, "encodeURIComponent('Hi Issam, do you also work in another language?')}\" target=\"_blank\" rel=\"noopener\">Don’t see yours? Ask me</a>",
            "encodeURIComponent('مرحباً عصام، هل تعمل بلغة أخرى أيضاً؟')}\" target=\"_blank\" rel=\"noopener\">لغتك غير موجودة؟ اسألني</a>")
    d = rep(d, "const en = LG.findIndex(m => m.l === 'en');", "const en = LG.findIndex(m => m.l === 'ar'); // the Arabic page starts in Arabic")
    # the language links: the wire runs from a name's left edge to the card, which now stands to its left
    d = rep(d, "x2 = c.left + 46 * U() - S.left", "x2 = c.right - 46 * U() - S.left")
    d = rep(d, "const x0 = a.right - S.left - 2, y0 = a.top + a.height / 2 - S.top, x2 = c.left - S.left + 2,",
            "const x0 = a.left - S.left + 2, y0 = a.top + a.height / 2 - S.top, x2 = c.right - S.left - 2,")
    d = rep(d, "d = `M${x0},${y0} C${x0 + 90 * k},${y0} ${x2 - 90 * k},${y2} ${x2},${y2}`;",
            "d = `M${x0},${y0} C${x0 - 90 * k},${y0} ${x2 + 90 * k},${y2} ${x2},${y2}`;")
    # the footer greets in Arabic unless the address asks for another language
    d = rep(d, "return (g ? g[0] : 'Hi Issam,') + ' ';", "return (g ? g[0] : 'مرحباً عصام،') + ' ';")
    d = rep(d, "const want = params.get('ft');", "const want = params.get('ft') || 'ar';")
    d = rep(d, "setLang({ name: 'yours', l: 'en' }, true);", "setLang({ name: 'تفهمها', l: 'ar' }, true);")
    d = rep(d, "'Sheikh Zayed Road and the DIFC towers by day, seen from the Burj Khalifa, the Gulf on the horizon'",
            "'شارع الشيخ زايد وأبراج مركز دبي المالي العالمي نهاراً من برج خليفة، والخليج في الأفق'")
    d = rep(d, "'Send it in English or Balochi'", "'أرسلها بالعربية أو البلوشية'")
    return d


if __name__ == "__main__":
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    (ROOT / "ar.html").write_text(build(src), encoding="utf-8", newline="")
    print("wrote ar.html")
