# Bench: Jewelry Repair Tickets

Support site, privacy policy and free printable jewelry repair templates for the Bench iPhone app.
GitHub Pages serves this repository from `main`, root: https://daria-kopaliani.github.io/benchtickets/

## Build

```sh
python3 build.py            # pages, sitemap.xml, robots.txt, then the PDFs and preview images
python3 build.py --no-pdf   # pages only
```

A second run gives no diff. The PDFs need Google Chrome or Chromium (headless `--print-to-pdf`) and
`pdftoppm` (poppler) for `preview.png`. The PDF bytes stay the same for the same Chrome version.

| Source | Output |
|---|---|
| `build.py` (page text, `APP_STORE_URL`) | `index.html`, `support/`, `privacy/`, `404.html`, `sitemap.xml`, `robots.txt`, `favicon.svg`, `.nojekyll` |
| `source/sheets/*.html`, `source/sheet.css` | the printable sheets on each template page |
| `make_pdfs.py` | `<template>/<template>.pdf` (US Letter) and `<template>/preview.png` |

The six template pages are `jewelry-repair-envelope-template/`, `jewelry-repair-intake-form/`,
`jewelry-repair-ticket/`, `jewelry-repair-price-list/`, `jewelry-repair-log/` and
`jewelry-repair-tracking-sheet/`. Each page prints only its sheets (print CSS), and each PDF is that print.
In a sheet source, `<!--repeat N-->...<!--/repeat-->` repeats a table row N times.

`google068d58def222c602.html` and `BingSiteAuth.xml` are search-engine verification files. Keep them;
the generator never removes files.

## App Store link

`APP_STORE_URL` in `build.py` is `None` until release. Then the pages say "Coming soon to the App Store"
with no link. Set the URL, run `python3 build.py`, and commit the result.

## Images

`assets/app-ticket.jpg` and `assets/app-label.jpg` are web-size copies of the app's simulator screenshots
(`screenshots/03-ticket.png`, and the top of `screenshots/06-envelope-label.png`) from the app repository.
They show the sample shop and no amounts.

## Rules

No money amounts anywhere, not even as examples: the amount fields on the templates stay blank.
No analytics, no cookies, no external scripts or fonts.
