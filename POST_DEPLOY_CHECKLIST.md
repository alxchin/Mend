# Post-Deploy Checklist

Things to set up once Mend has a real, live domain (i.e. right after
`DEPLOY_CHECKLIST.md` is done and the site is actually up). These items need a
real deployed URL to configure, which is why they're not in the pre-deploy
list — add to this as new post-launch items come up.

## Analytics

- [ ] **Add Cloudflare Web Analytics** to track general visitor traffic to
  the landing page (visits, page views, referrers, countries). Chosen over
  Google Analytics because it's free, cookieless, and needs no
  cookie-consent banner; doesn't require moving DNS to Cloudflare. Steps:
  1. Sign up at [dash.cloudflare.com](https://dash.cloudflare.com) (or log
     in if already have an account).
  2. **Analytics & Logs → Web Analytics → Add a site**, enter the live
     domain.
  3. Copy the JS snippet / `data-cf-beacon` token it gives you.
  4. Paste the token to Claude to wire into `frontend/index.html`.
  - This only tracks page views/visitors, not app usage — signups, uploads,
    and experiments run are already recorded in Postgres (`users`,
    `images`, `experiments` tables) and queryable directly via SQL any time,
    no extra setup needed.

## SEO (getting found on Google)

### Already done (2026-09-23), no domain needed

- [x] Real `<title>` + meta description in `frontend/index.html` (was
  previously the Vite default `<title>frontend</title>` — a real bug, not
  just missing SEO).
- [x] Open Graph / Twitter card tags, a `meta name="keywords"` hint, and a
  `WebApplication` JSON-LD structured-data block in `frontend/index.html`.
- [x] `frontend/public/robots.txt` and `frontend/public/sitemap.xml`
  created, but both contain the placeholder `REPLACE-WITH-REAL-DOMAIN` —
  **must be swapped for the real domain before/at deploy**, or they're
  inert.
- [x] Descriptive alt text on sample-image thumbnails
  (`SampleDatasets.tsx`, `ImageUploader.tsx`) — user-uploaded working
  images keep their real filename as alt text on purpose (accurate >
  keyword-stuffed for dynamic content).
- Keyword strategy: targeting long-tail, low-competition phrases that
  match what the app actually does, instead of competing head-on with
  huge commercial "photo enhancer" apps (Fotor/Remini/Canva/VanceAI, which
  a new domain can't outrank for years). Target phrases baked into the
  title/description/keywords meta above: "interactive image processing
  playground," "learn image processing online," "image denoising demo,"
  "FFT spectrum visualizer," "PSNR SSIM calculator," "before and after
  image comparison tool," "Wiener deconvolution demo," "CLAHE image
  enhancement." Ranking for the brand name "Mend" itself will be easy once
  indexed; ranking for generic terms like "image enhancer" is a long-term/
  unlikely win, not a launch-day goal — revisit and refine this list based
  on actual Search Console query data once it's flowing in.

### Needs the live domain

- [ ] Replace `REPLACE-WITH-REAL-DOMAIN` in `frontend/public/robots.txt`
  and `frontend/public/sitemap.xml` with the real deployed domain.
- [ ] Add `<link rel="canonical" href="https://real-domain/">` (absolute
  URL) back to `frontend/index.html` — removed pre-deploy because
  `href="/"` broke the Vite build (its HTML plugin tries to resolve
  `link` `href`s as local asset paths, and `/` resolves to a directory,
  not a file — EISDIR). Also add `og:url`/`twitter:image` meta tags —
  `og:image` needs an absolute URL to a real hosted image (e.g. a
  1200×630 screenshot/social card of the app), can't be set to a relative
  path pre-deploy.
- [ ] Submit the site to
  [Google Search Console](https://search.google.com/search-console) (free)
  once live — verify domain ownership (DNS TXT record or HTML file
  upload), submit `sitemap.xml`, and request indexing. **This step needs
  your own Google account and DNS/host access — Claude can't do it, but
  can walk through it step-by-step live once the domain exists.** This is
  what actually gets the page crawled promptly rather than waiting weeks
  for organic discovery.
