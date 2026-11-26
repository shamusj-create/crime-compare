# Release verification

## Monthly publication repair — 5 November 2026

The failure in [CI run 41447779659](https://github.com/shamusj-create/crime-compare/actions/runs/41447779659) was reproduced locally. Commit `91fc642` had added the shared Cloudflare analytics controller to standalone discovery pages, while `test_canonical_metadata_schema_and_standalone_links` still required its absence. The same Python suite runs before monthly publication, so the stale assertion would also block that job.

The corrected test requires exactly `/audience.js` on every generated non-root page, including privacy, while the root retains its separate Vite-bundle checks. The live verifier still rejects unexpected scripts. The deployment, discovery and historical GA4 guides now distinguish the current implementation from the retired trackers.

Both snapshot validators, 81 Python tests, 26 Node tests, TypeScript, the production build and offline verification of all 84 discovery pages passed. Read-only production verification against that build passed all 84 HTML pages, sitemap/manifest records and the social image without executing analytics. This verifies the existing publication and the repaired checks; it does not claim that the next scheduled event has already run.

The monthly health check remains active for the sixth at 09:00 Europe/London. Its saved prompt uses `/Users/seanj/crime-compare`, explicitly selects `.venv/bin/python` and follows the current analytics implementation. The original chat's old workspace path resolves through the preserved symlink to the new checkout. GitHub workflow access, the required encrypted deployment-secret names and the Pages project variable were checked without exposing credentials.

## Original release — 22 October 2026

Live app: https://crime.compare/
Source: https://github.com/shamusj-create/crime-compare

Verified metadata release: commit `17f803aeb95b6c34fe657532ca784d1456ef9bc7`, Cloudflare deployment `ca0865e4`; [CI run 39803909722](https://github.com/shamusj-create/crime-compare/actions/runs/39803909722) passed. The preceding rich-profile release `9d15808`, deployment `5a7f9324`, passed [CI run 39799183022](https://github.com/shamusj-create/crime-compare/actions/runs/39799183022).

Cloudflare Registrar confirmed registration of `crime.compare` on 22 October 2026 for US$25.20 for one year. Domain management shows Active status and expiry on 22 October 2027; auto-renew is on, currently quoted at US$25.20/year and scheduled for 22 September 2027. Pages reports the apex Active with SSL enabled. Independent HTTPS checks matched HTML, assets, datasets, status hashes, robots and sitemap to the deployed build. Browser verification at the apex confirmed 25 official categories, the default force view, remote data without fallback and the correct canonical URL. `www.crime.compare` independently returned HTTPS 200 over trusted TLS 1.3, with byte-identical built HTML and the apex canonical URL. Both HTTP hosts return 301 to their corresponding HTTPS host, preserving query strings.

## Verified behaviour

- Official quarterly data: 43 forces, 10 regional units, national reference and 25 crime measures; counts reconciled with current ONS and revised Home Office tables; exact ONS population denominators. Rare measures display per 100,000 residents; others display per 1,000. Parent groups, components and weapon collections overlap and are labelled accordingly.
- Actual monthly mapping data through August 2026. Missing force submissions suppress affected rolling-year comparisons, including their regional aggregates. City of London resident-rate ranking suppressed.
- Real ONS mini maps and interactive context map. Blue highlights match the politicians.compare visual family.
- Browser testing through the Codex in-app Chromium browser, at 1280×720, 768×1024 and 390×844. Inspected masthead, serif typography, palette/rules, controls, map silhouettes, row alignment, mobile wrapping, dialogs and visible focus. No horizontal body overflow or broken map assets observed.
- Geography/source/measure/category switching, missing-data detail, search/empty/reset state, Wales filtering, ascending rates, area detail and side-by-side comparisons work.
- Live CSV downloaded and parsed: four Welsh forces, correct dates and explicit monthly source provenance. Citation copy confirmed in the live app.
- Escape dismisses native dialogs. Focus outline visible on mobile search. Reduced-motion CSS disables smooth scrolling/transitions.
- Public raw GitHub data returned HTTP 200 with CORS allowed; both snapshot SHA-256 values matched check status. Production app loaded remote data without a fallback notice.
- Packaged-data fallback tested at a local preview with an unavailable online source. Area comparisons remained usable and the app explicitly labelled the packaged record and its source-check date.
- Live Cloudflare bundled JSON compared byte-for-byte against the build for crime, monthly, refresh-status and geography.

## Checks

- TypeScript and Vite production build passed.
- Sixteen Node comparison/profile/CSV tests passed.
- Twenty-nine Python ingestion and integrity tests passed.
- Workflow syntax passed actionlint. Shell and embedded Python syntax checked.
- GitHub app verification succeeded: https://github.com/shamusj-create/crime-compare/actions/runs/39788834819
- Full live refresh succeeded: https://github.com/shamusj-create/crime-compare/actions/runs/39788999483
- The live refresh used the built-in repository token only, published one validated data commit and skipped optional Cloudflare code upload.
- The rich-profile release passed CI: https://github.com/shamusj-create/crime-compare/actions/runs/39799183022
- The deployed metadata release passed CI: https://github.com/shamusj-create/crime-compare/actions/runs/39803909722

## Operational limits

Monthly checks start at 12:17 UTC on the fifth. The retry slots and completion checks are documented in the [deployment guide](../deploy/cloudflare-pages.md#4-enable-and-verify-monthly-updates). GitHub schedules are best effort; check failure notifications. Quarterly official releases and monthly provisional observations remain separate. GitHub public raw-file CDN propagation can delay visibility briefly. Cloudflare static serving and standard public-repository Actions use free tiers; the registered custom domain is an independent annual expense. Testing covered one browser engine and simulated sizes, not all physical devices or field performance.

## Rich force-profile update, 22 October 2026

Local browser checks confirmed that a fresh visit opens police force areas, while an explicit region selection survives reload. The official selector now contains 25 measures in three groups. Homicide displays per 100,000 and retains source-suppressed changes. Knife/firearm histories retain real dates; the firearm national reference correctly excludes BTP. Selecting a crime type in a profile updates the shareable URL and survives reload.

The monthly Dorset profile reconciles its annual total (41,899 versus 44,548, down 5.95%) and August counts (4,068 versus 3,563, up 14.17%). The grouped monthly bars, exact-figures disclosure, category navigation and full-area CSV download were exercised. Greater Manchester shows unavailable annual/monthly values and incomplete-coverage notes, with no invented zeros or trend. Desktop and 390px mobile layouts were checked, including horizontal scrolling inside data tables.

The production build, 16 Node tests, 29 Python tests and both published-snapshot validators passed. Both snapshot hashes match refresh-status; all monthly metric values remain unchanged after rebuilding their provenance against the expanded official snapshot. The rich-profile update was published from commit `9d15808` in deployment `5a7f9324` and passed CI run `39799183022`. Custom-domain metadata was subsequently deployed in commit `17f803a`, deployment `ca0865e4`, and verified over HTTPS at `crime.compare`.

## Optional GA4 release, 22 October 2026

The consent controller and public privacy notice were deployed from commit `a7ff826` in Cloudflare deployment `77451b43`; [CI run 39810368507](https://github.com/shamusj-create/crime-compare/actions/runs/39810368507) passed. The dedicated crime.compare property is `560206660`, measurement ID `G-6DZZ4SE8DG`. Settings and reporting links are in the [measurement release record](ga4-measurement-release-2026-10-22.md).

Live checks found no Google requests before consent or after **No thanks** and reload. The owner/test marker was set before acceptance; `www` observed the shared declined choice and marker. The 390 × 844 prompt fitted without horizontal overflow, with equally sized 42-pixel buttons. Desktop proof is `artifacts/analytics-2026-10-22/consent-desktop.jpg`. Twelve controller lifecycle/privacy tests passed, covering sanitized defaults, withdrawal, expiry, shared-host changes and failed-storage reloads.

Scripts, public configuration, datasets, manifests and status matched the build. The privacy HTML differs only through Cloudflare's expected email-protection substitutions and same-origin decoding script. A comparison of `17f803a` and `a7ff826` found no changed files under `public/data`; the statistics and monthly-refresh record were preserved. No paid upgrade or additional runtime service was added.

The first opt-in test failed its activation gate because Enhanced Measurement was still enabled remotely and emitted automatic history views. The individual interactions, advanced history setting and master switch were disabled and saved; a full settings reload confirmed the correction. The controller code was unchanged. Fresh cache-disabled tests then verified tag 200/collection 204, canonical manual-only page addresses, no extra view after crime/search/profile changes and a 12-second flush, and exactly the expected two views for official-source/region switching. A fresh `www` privacy visit collected only canonical `/privacy` with owner/test flags. Withdrawal through `www` declined both hosts, cleared their accessible GA cookies and stopped later Google requests.

Final delayed monitoring for more than 10 seconds found zero Google requests on both hosts, and reloading the declined apex also produced zero. The setup browser was left owner/test marked and hard excluded; cache overrides were restored. Local evidence is in ignored `artifacts/analytics-2026-10-22/collection-verification.json`, `verified-browser-excluded.jpg` and `enhanced-measurement-off.jpg`.

**The first complete verified measurement day is 23 October 2026.** These tests establish initial transport, sanitization and consent behaviour; ongoing collection health must be checked for every reporting period. No real advertiser report or historical audience claim has been generated.


## Discoverability release, 22 October 2026

Code commit `e425f8728fca52622bbf23f52e9aa4c096b56bb6`, Cloudflare deployment `5bd347ba`; [CI run 39827868778](https://github.com/shamusj-create/crime-compare/actions/runs/39827868778) passed. Both published snapshot validators, 81 Python tests, 34 Node tests, TypeScript and the production build passed. No file under `public/data/` changed in the release.

The generated set contains 84 canonical URLs, including 43 force profiles, ten regional profiles, 25 category pages, two directories, methodology, sources, root and privacy. All pages passed live semantic verification against the build at both `5bd347ba.crime-compare.pages.dev` and `crime.compare`, along with exact manifest/social-image checks and sitemap URL/date checks. An independent audit reconciled 2,650 HTML table rows with the validated source data, including rate denominators, JavaScript rounding and suppressed percentages.

Desktop and 390×844 browser checks covered force/category/directory layouts and bounded table scrolling. A Cleveland page linked into the correct interactive profile with the matching count and rate; dynamic metadata and the apex canonical remained correct. Screenshots are in ignored `artifacts/discoverability-2026-10-22/`. Temporary browser viewport overrides were reset.

Standalone discovery pages load no analytics. The controller’s seven coarse virtual paths remain unchanged; a regression test protects detailed routes, and privacy/report limitations explain the unmeasured coverage. The owner subsequently approved the dedicated publishing credential on 22 October 2026. Both encrypted GitHub deployment secrets and the `crime-compare` project variable are configured; the verification outcome is recorded below. Search engines and social services still need to recrawl; no indexing, rank or Search Console/Bing ownership setup is claimed.


## Automatic monthly static publication, 22 October 2026

The owner approved creation of a dedicated persistent account-level Cloudflare Pages edit token and encrypted storage in the crime-compare repository. The token and existing account identifier are saved as Actions secrets; the Pages project variable was enabled last. No credential value was printed or committed, and the restricted temporary plaintext file was removed after encrypted storage. GitHub reports the workflow as active.

Initial runs uploaded successfully but their strict production script check exposed Cloudflare’s separate domain-level RUM beacon outside the UK/EEA. Pages project Web Analytics fields were empty. Diagnostic commit `c6a7d4f` retained unknown-script rejection and added expected/received public script URLs to failures. Cloudflare **Speed → Real User Measurements → Disable completely** was saved for crime.compare; a fresh dashboard reload confirmed the disabled status. No GA4 controller, filtering, consent or data-selection behaviour changed.

[Full run 39833556614](https://github.com/shamusj-create/crime-compare/actions/runs/39833556614) then passed: both source retrievals, validators, 81 Python tests, 34 Node tests, typecheck/build, verified snapshot commit `914bb6b`, Cloudflare upload to [`df0f97e8`](https://df0f97e8.crime-compare.pages.dev), byte checks of all five JSON files, representative exact-deployment checks and all 84 production discovery pages. Sitemap, manifest, social preview and script-set checks all passed from the GitHub runner. Figures and semantic modification dates stayed unchanged; the successful source-check timestamp advanced.

The schedule remains 12:17 UTC on the fifth of each month, next due 5 November 2026 at 12:17 UK time. Scheduled delivery is best effort; a successful manual run verifies the configured route, not a future cron event. Evidence is saved in ignored `artifacts/discoverability-2026-10-22/monthly-publication-success.jpg`, `pages-token-active.jpg` and `cloudflare-rum-disabled.jpg`. This uses the existing static hosting and standard public GitHub runner, with no new paid service.
