Issam Albalushi website
Handover copy, 11 December 2026

WHAT IS IN THIS FOLDER
A finished static website: one page (index.html) with its photos, fonts, icons and scripts.
No build step, no database, nothing to install.
To look at it before it goes online, open index.html in a browser on a computer.

TO PUT IT ONLINE
Upload everything in this folder, exactly as it is, to any static web host (Vercel, Netlify,
Cloudflare Pages, or an ordinary web server). index.html is the home page.
On Vercel: create a new project from this folder. vercel.json only tells it to cache the fonts.
Search engines are allowed to list this copy.

DOMAIN
The site is set up for its own domain, https://askissam.com. That address appears near the
top of index.html (canonical, og:url, og:image, twitter:image and the structured data) and in
robots.txt and sitemap.xml. If the domain ever changes, replace https://askissam.com
everywhere it appears in those three files.

HOSTING
The site is served by GitHub Pages from the main branch of the GitHub repository. CNAME holds
the domain (askissam.com); .nojekyll tells GitHub to serve the files exactly as they are.
vercel.json is only read by Vercel and does nothing on GitHub Pages.

SERVICE PAGES
company-setup.html, pro-visas.html, translation.html, interpreting.html, lawyers.html and
property.html are generated from index.html, so they always carry its exact design. Do not
edit them by hand. After any change to index.html, run:
    python _build/make_service_pages.py
Each page's words (headline, FAQ, photo) live at the top of that script.

ARABIC PAGE
ar.html (askissam.com/ar) is also generated from index.html, mirrored right to left, with every
word in Arabic. Do not edit it by hand. After any change to index.html, also run:
    python _build/make_arabic.py
If a change to index.html alters text the script replaces, it stops and names the line to update.
The Arabic text should be read by Issam before it is shared widely.

SEO / GEO / AEO
index.html carries a canonical link, a robots directive, Open Graph and Twitter cards, and a
JSON-LD knowledge graph (ProfessionalService, Person, WebSite, WebPage and the six services)
that search engines and AI answer engines read. robots.txt welcomes the AI crawlers by name and
points to sitemap.xml. After the site is live, submit https://askissam.com/sitemap.xml in
Google Search Console and Bing Webmaster Tools.

NOT INCLUDED
The menu links "Press" and "العربية" (Arabic) are placeholders: there is no Press section
(it needs Issam's press clippings) and no Arabic version in this copy.
"Services", "About" and every WhatsApp button work.

KEEP
- The photo credits on the service cards. Most of those photos are under Creative Commons
  licences (CC BY, CC BY-SA) that require the credit.
- Fonts: Kufam, Onest, Noto Sans SC and Noto Sans Devanagari, from Google Fonts under the
  SIL Open Font License (free, commercial use included).
- Scripts: GSAP 3.15.0 (free, commercial use included) and Lenis 1.3.26 (MIT licence).

CHANGING THINGS
All text, styles and code are in index.html.
The WhatsApp buttons go to wa.me/96872738685.
Share picture: assets/share-card.jpg (1200 x 630).
Tab icon: assets/icon.svg, with favicon.ico, assets/icon-32.png and assets/apple-touch-icon.png.
