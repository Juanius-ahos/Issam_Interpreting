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

WHEN IT HAS ITS OWN DOMAIN
Open index.html in a text editor and replace
    https://premium-interpreter-preview.vercel.app
with the new address. It appears twice, near the top (og:url and og:image). Those two lines
decide the picture WhatsApp and other apps show when the link is shared.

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
