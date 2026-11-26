# Static discovery pages

Crime.compare's discovery pages present readable HTML from the same validated public data used by the comparison app. They do not require JavaScript to read the tables, definitions, source links or navigation. Search inclusion and ranking remain decisions made by search services; these pages do not establish that the site has been indexed.

## Scope

The bounded discovery set contains **84 canonical URLs**:

- The homepage and existing privacy notice.
- `/areas/` and 53 `/areas/{ONS-code}/` profiles: 43 police force areas and nine English regions plus Wales.
- `/crime/` and 25 `/crime/{category-id}/` official category comparisons.
- `/methodology/` and `/sources/`.

One area profile provides its crime measures together; one category comparison provides the relevant force and regional tables. Search strings, filters, sorting, area/category combinations, comparison selections and dates do not create additional discovery pages. These are England and Wales comparisons, rather than coverage of all UK nations or every local authority.

The official snapshot currently compares July 2025–June 2026, published on 22 October 2026. Its population denominators, per-1,000 or per-100,000 display units, suppressed annual changes, overlapping categories and area-specific limitations must remain visible. City of London's count is available, but its resident-based rate is unsuitable for ranking. The official national reference includes British Transport Police for most measures; firearms excludes it. Regional and force comparisons exclude BTP.

The app also offers a distinct provisional Police.uk monthly layer. Its categories, reporting coverage and observation periods differ from the official dataset. Monthly gaps must not become zero, and official figures must not be presented as monthly observations. Discovery pages use the stated official snapshot and link to the interactive comparisons for the separately labelled monthly layer. A future source release may revise historical values.

## Metadata and provenance

Each discovery page has its own initial title, description, canonical URL, Open Graph/Twitter sharing metadata and structured data. Canonical addresses use `https://crime.compare/` with the generated route, without queries or fragments. The social card is the local 1,200 × 630 PNG at `/social-card.png`. Structured data describes the page, breadcrumbs and supported public facts; it does not add reviews, ratings, personal-risk estimates or an overall safety score.

`discovery-manifest.json` binds the canonical page set, page paths, titles, descriptions, semantic content hashes and meaningful modification dates. The sitemap contains the same canonical URLs and dates. Page snapshot markers identify the comparison period. The semantic hash excludes routine source-check timestamps; a successful monthly check with unchanged figures does not create a new observation period or pretend every page's substance changed.

Visible tables and structured data must describe the same snapshot. A checked-at timestamp, source publication date, comparison start/end and population reference year have different meanings. Keep those dates separate. Source links and the public source manifests allow readers to trace the derived comparison back to the official release. Map attribution remains separate from the crime-data licence.

## Build and monthly publication

`scripts/build_discovery_pages.py` generates the pages after Vite builds the app and validates them against the committed semantic manifest. Its offline `validate(output, public_dir)` function checks the candidate directory without making network requests. After an intentional source-data or page-copy change, refresh the manifest and build:

```sh
python3 scripts/build_discovery_pages.py --write-manifest
npm run build
python3 scripts/build_discovery_pages.py --check --output dist
```

The monthly workflow first retrieves and validates the official and Police.uk sources, records their real source-check status and runs the existing tests. Discovery generation must use those exact local snapshots. Publication must upload the resulting verified static directory in the **same workflow run**. A GitHub data commit on its own cannot update HTML or the sitemap already hosted on Cloudflare.

The existing app's raw-GitHub JSON refresh and packaged fallback continue to work. Static discovery snapshots require Cloudflare publication as well. During a failed deployment, the preceding static pages remain explicitly dated; a newer interactive remote snapshot does not change the period printed in older static HTML.

**Verified release:** commit `e425f8728fca52622bbf23f52e9aa4c096b56bb6`, Cloudflare deployment [`5bd347ba`](https://5bd347ba.crime-compare.pages.dev), published 22 October 2026. [CI run 39827868778](https://github.com/shamusj-create/crime-compare/actions/runs/39827868778) passed all 81 Python and 34 Node tests plus source validation and the production build. Live verification reconciled all 84 pages, the sitemap, manifest and social image on both the deployment origin and crime.compare. Desktop/mobile browser checks and a force-page link into the correct interactive profile passed. An independent audit reconciled 2,650 table rows against the same public snapshot using JavaScript rounding rules.

**Automatic static uploads: configured on 22 October 2026.** After the owner approved the persistent account-level Pages edit access and encrypted GitHub storage, the dedicated `CrimeLedger monthly static publication` token was created and saved as `CLOUDFLARE_API_TOKEN`. The existing account identifier is stored as `CLOUDFLARE_ACCOUNT_ID`; the `CLOUDFLARE_PAGES_PROJECT` variable was set to `crime-compare` only after both secrets were present. Its scope remains Cloudflare Pages edit across the approved account. The temporary plaintext file was removed immediately after encrypted storage, and the token value was not printed or committed. Full publication test [39833556614](https://github.com/shamusj-create/crime-compare/actions/runs/39833556614) subsequently passed after the hosting configuration correction below. The [deployment guide](../deploy/cloudflare-pages.md) records the recovery procedure. No credential belongs in source files, reports or browser assets.

The first publication tests uploaded successfully but correctly failed production verification because Cloudflare appended its `static.cloudflareinsights.com/beacon.min.js` RUM script outside the build. The Pages project’s own analytics fields were empty; the separate domain-level **Speed → Real User Measurements** setting was responsible. Cloudflare [documents automatic RUM on free zones, with the UK/EEA excluded](https://developers.cloudflare.com/speed/observatory/rum-beacon/), which explains why local UK responses did not expose the injection. On 22 October 2026, **Disable completely** was saved for crime.compare and a full dashboard reload confirmed “RUM is currently disabled for this zone.” GA4’s consent controller and seven coarse paths were unchanged. The verifier retains its rejection of unexpected scripts; diagnostic commit `c6a7d4f` adds public script references to failure messages.

**End-to-end publication verified:** [run 39833556614](https://github.com/shamusj-create/crime-compare/actions/runs/39833556614) completed successfully on 22 October 2026, publishing validated snapshot commit `914bb6b` to [`df0f97e8.crime-compare.pages.dev`](https://df0f97e8.crime-compare.pages.dev). Both source retrievers, validators, 81 Python tests, 34 Node tests and the build passed. All five deployed JSON files matched the build. Discovery verification passed on the exact deployment and on all 84 production pages, with matching sitemap, manifest and social image, and no unexpected analytics script. The statistics and semantic page dates were unchanged; only the real successful check record advanced.

The [5 November scheduled run](https://github.com/shamusj-create/crime-compare/actions/runs/42098937414) succeeded after a delay of more than seven hours. The workflow now has three retry slots after the primary attempt. A scheduled job skips collection only after the guard matches the current published source check to a successful verification. See the [deployment guide](../deploy/cloudflare-pages.md#4-enable-and-verify-monthly-updates) for the schedule and manual recovery procedure.

This route uses static builds, the existing free-hosting pipeline and a dedicated deployment credential; it adds no paid search, rendering or reporting service. Scheduled runs are best effort. Keep workflow failure notifications enabled and inspect missed or failed source/publication checks.

## Verification

The generator's offline checks validate all generated pages. The live verifier then reconciles the public responses with that verified directory:

```sh
python3 -m unittest discover -s scripts -p 'test_discovery_live.py' -v
python3 scripts/verify_discovery_live.py --site-dir dist
python3 scripts/verify_discovery_live.py --site-dir dist --all
```

The default live check covers the homepage, both directories, an area profile, a category comparison, methodology, sources and privacy. `--all` checks every manifest/sitemap HTML page. It compares the public manifest bytes, sitemap URLs/dates, title, canonical, metadata, parsed JSON-LD, visible initial text, snapshot markers, links and scripts. It also verifies the exact social-card bytes and PNG dimensions. Wrong content types, unexpected redirects, altered figures, unsafe executable markup and production indexing blocks fail verification. Sitemap XML may differ in insignificant whitespace.

Cloudflare's email protection can rewrite contact links and add its same-origin decoder script. The verifier decodes and compares the protected address and mailto target; it does not ignore contact content or accept arbitrary injected scripts. Full HTML byte checks are intentionally avoided for this transform.

To inspect an exact deployment before production:

```sh
python3 scripts/verify_discovery_live.py --site-dir dist --origin https://DEPLOYMENT.crime-compare.pages.dev --all
```

`--origin` aliases `--base-url`; `--output` aliases `--site-dir`. Preview canonical metadata must still point to crime.compare. Cloudflare may correctly add a preview-only `X-Robots-Tag: noindex`; that response header is allowed on Pages preview origins, while noindex in the built HTML is rejected everywhere. Run production verification separately after publication. The verifier makes ordinary read-only HTTP requests, executes no scripts and sends no analytics events.

## Analytics and reporting scope

Since commit `91fc642` on 2 November 2026, standalone discovery pages include the shared `/audience.js` Cloudflare Web Analytics controller. The controller provides aggregate measurement by default, respects existing refusals, owner/test exclusions and browser privacy signals, and offers an opt-out through the privacy page. GA4 and Minilytics are retired. Use the current code and public privacy notice when checking a publication; the 22 October release evidence above describes the former implementation.

The [GA4 advertiser reporting pack](analytics-advertiser-reporting.md) applies only to historical periods when that implementation was verified as collecting. Its seven coarse virtual paths and consented audience cannot be combined with current Cloudflare reports as one continuous measurement series. Verify actual deployment and collection dates before making audience claims; missing collection is not evidence of zero readership.

Live discovery verification makes read-only HTTP requests and does not execute the controller or send analytics events. It requires the script references in the verified build and rejects additional injected scripts; the intended controller does not justify allowing Cloudflare's automatic RUM injection separately.
