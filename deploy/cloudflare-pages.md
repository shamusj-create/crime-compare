# Free Cloudflare Pages setup

Cloudflare Pages serves the static application. A dedicated public GitHub repository holds the app and its validated JSON snapshots. The hosted app fetches those public static files and falls back to the data packaged with its last code deployment if the remote snapshot is unavailable or fails integrity checks.

The scheduled GitHub workflow updates the repository’s data and rebuilds the crawlable discovery pages, then uploads the verified static build to the existing Pages project. The interactive comparison also retains its integrity-checked public GitHub data route. Static search pages need a deployment to update; their dates always describe the actual observations.

## Current release

The default branch moved to Cloudflare Web Analytics in `91fc642` on 2 November 2026. Its shared `/audience.js` controller is intentionally included on all discovery pages. Use the current code and public privacy notice for analytics behavior; the GA4 evidence below and in older runbooks is historical. Production verification must compare scripts with the corresponding verified publication build and continue rejecting additional injected scripts. Read-only checks must not execute analytics beacons or change measurement preferences.

The discovery release is `e425f87`, deployment `5bd347ba`, with [passing CI](https://github.com/shamusj-create/crime-compare/actions/runs/39827868778) and live checks of all 84 pages on the deployment and production origins. The owner approved the dedicated Pages edit token on 22 October 2026. Both encrypted GitHub deployment secrets and the `crime-compare` Pages project variable are configured, enabling scheduled static uploads. [Full publication run 39833556614](https://github.com/shamusj-create/crime-compare/actions/runs/39833556614) passed and published snapshot `914bb6b` to deployment `df0f97e8`, including exact JSON checks and all 84 production discovery pages. See the [discovery release guide](../docs/discoverability.md).

The public repository is [shamusj-create/crime-compare](https://github.com/shamusj-create/crime-compare), with default branch `main`. Cloudflare Pages project `crime-compare` serves [crime.compare](https://crime.compare/), [www.crime.compare](https://www.crime.compare/) and [crime-compare.pages.dev](https://crime-compare.pages.dev/). Metadata release `17f803a` is verified in deployment `ca0865e4` and passed [CI run 39803909722](https://github.com/shamusj-create/crime-compare/actions/runs/39803909722).

The canonical hostname `https://crime.compare/` is Active with SSL enabled. HTTPS checks matched HTML, assets, dataset/status hashes, robots and sitemap to the deployed build. `www.crime.compare` also returns HTTPS 200 with matching HTML and the apex canonical URL. Both HTTP hosts redirect to their corresponding HTTPS host, preserving queries. Cloudflare Registrar confirmed the US$25.20 one-year purchase on 22 October 2026; expiry is 22 October 2027, with auto-renew enabled and currently quoted at US$25.20/year. The following instructions serve as a rebuild/recovery runbook.

## Costs and limits

| Component | Default setup |
|---|---|
| Static application | Cloudflare Pages Free plan |
| Public data snapshots | Static files in the public GitHub repository |
| Monthly source collection | Standard GitHub-hosted Ubuntu runner in the public repository |
| Scheduled deployment credentials | A dedicated account-scoped Pages edit token stored as an encrypted GitHub repository secret; built-in repository token for snapshot commits |
| Database, paid API or runtime server | None |
| Audience measurement | Cloudflare Web Analytics through the shared opt-out controller |
| Hostname | Free `*.pages.dev`; a custom domain is an optional annual purchase |

Cloudflare lists unlimited static requests/bandwidth, 500 builds per month, one concurrent build, 20,000 files per site and 25 MiB per file. The application uses no Pages Functions, Workers, database or storage service. See [Pages pricing](https://www.cloudflare.com/developer-platform/products/pages/) and [current limits](https://developers.cloudflare.com/pages/platform/limits/).

GitHub [does not charge for standard hosted runners in public repositories](https://docs.github.com/en/billing/concepts/product-billing/github-actions). This workflow uses `ubuntu-latest`, no larger runners and no uploaded workflow artifacts. Private repositories have an included quota and can incur charges beyond it. Keep this data repository public for the documented free route and browser access to its raw JSON.

GitHub's public file service is an external dependency. The app's bundled fallback keeps the site usable when it is unavailable and must be presented as the fallback snapshot, with its own actual dates. CDN propagation can delay the appearance of a new data commit. Free plans and their limits can change; this configuration enables no paid subscription.

## 1. Create the publication repository

Create a dedicated public GitHub repository named `shamusj-create/crime-compare`, with default branch `main`, and push this project. Include the source, lockfile, generated `public/data/` JSON, `scripts/`, `.github/` and static map assets. Keep local environments, source download caches, `node_modules/`, `dist/` and credentials out of Git.

The workflow must exist on the default branch. It uses `GITHUB_TOKEN` with `contents: write` only in its publication job. Repository or organisation rules must allow that job to push its data commit. If every commit requires a pull request, arrange an approved bot publication path before enabling automatic refresh; do not weaken unrelated protections to make the job pass.

The data base URL is:

```text
https://raw.githubusercontent.com/shamusj-create/crime-compare/main/public/data
```

If the owner, repository or branch changes, rebuild the application with the corresponding URL.

## 2. Build the application against public static data

After reviewing the source snapshots, run:

```bash
npm ci
npm run typecheck
npm test
npm run refresh:discovery
VITE_DATA_BASE_URL=https://raw.githubusercontent.com/shamusj-create/crime-compare/main/public/data npm run build
```

`VITE_DATA_BASE_URL` is a public build setting, not a credential. The `dist/` directory contains the app plus bundled fallback data. The monthly workflow builds against its own repository/default-branch URL automatically.

Check that the public raw JSON URLs work without sign-in and that browser requests can read them. Test the app with the source reachable and unavailable: successful remote data must match the hashes in its refresh status; fallback data must retain their real observation dates.

## 3. Create and upload to a dedicated Pages project

Use a Cloudflare account on the Free plan. In **Workers & Pages**, create a **Pages / Direct Upload** project named `crime-compare` (or another available name), with production branch `main`. Upload the verified `dist/` directory.

Alternatively, use Cloudflare's official Wrangler CLI with the operator's existing interactive login:

```bash
npx wrangler@4.136.3 login
npx wrangler@4.136.3 pages project create crime-compare --production-branch main --force
npx wrangler@4.136.3 pages deploy dist --project-name crime-compare --branch main
```

The committed `wrangler.jsonc` points to `dist/` and contains no account identifier or secret. Change its `name` if you choose a different project name.

The `--force` flag on initial project creation selects the existing Pages platform when Wrangler otherwise delegates a new project to Workers. It is only for creation; the normal upload command above needs no such flag. This is a Direct Upload project: no Cloudflare GitHub integration is needed. Cloudflare documents that it cannot later be converted into a Git-integrated project; a new project would be required. See [Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/).

Verify the Pages production address, interface, source periods, raw source links and remote-data/fallback behaviour. Code releases require another static upload; monthly data commits are consumed by the existing application.

## 4. Enable and verify monthly updates

In GitHub **Actions → Refresh public crime data → Run workflow**, select `main` and leave **Publish the verified app and discovery pages to Cloudflare** enabled. Scheduled runs publish the verified build when the Pages project variable is configured. Without that variable, the original data-only monthly route continues; the deployed discovery HTML remains its explicitly dated snapshot. A manual data-only run remains available for recovery, but does not update the static discovery pages.

The job:

1. Retrieves and validates the official quarterly England and Wales sources.
2. Refreshes the separate monthly police.uk data layer.
3. Writes `refresh-status.json` with the successful check time, updated/unchanged result, official dataset hash and monthly dataset hash. Observation periods and source publication dates remain separate.
4. Rebuilds the semantic discovery manifest from the validated snapshots; unchanged content retains its previous modification date. Runs both offline validators, Python tests, type checks, app tests and the static build.
5. Checks deployment configuration before publication. Rejects a branch that moved during the run, then commits only changed data files and `public/discovery-manifest.json`. It never force-pushes.
6. Uploads the verified `dist/` to the existing Pages project in the same run and checks the live JSON, sitemap, discovery manifest, representative initial HTML pages and social preview.

A download, parsing, validation, test, build or push failure stops publication. The preceding complete remote snapshot and the existing Cloudflare app remain available. After a successful run, verify that the public raw JSON files contain the new status/hash set and that the live app loads the same values. A complete refresh is published by one Git commit.

The first attempt runs at **12:17 UTC on the 5th of each month**. The workflow also has retry slots at **15:47 and 19:17 UTC on the 5th** and **06:47 UTC on the 6th**. The publication lock serializes attempts. A scheduled attempt skips collection only when the current public status matches the repository and a successful workflow verified that publication. When Cloudflare publication is disabled, the guard checks the repository status and the corresponding successful data commit step. A failed upload or failed live verification remains eligible for retry. Manual runs can force a refresh.

GitHub can delay or drop scheduled jobs. If no attempt succeeds, use the manual workflow. If scheduling is disabled, re-enable the workflow in Actions. A successful source check can find unchanged figures, and the public status records the real check date separately from the observation period. See [GitHub schedule behaviour](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

No second push-triggered workflow is required. GitHub's [restriction on workflows triggered by `GITHUB_TOKEN` pushes](https://docs.github.com/en/actions/concepts/security/github_token) therefore does not interrupt this update route.

## Keep automatic analytics injection disabled

For the crime.compare domain, **Speed → Real User Measurements (RUM) → Disable completely** is saved and was confirmed after reload on 22 October 2026. This is separate from Pages project Web Analytics and the account’s Web Analytics site list. Cloudflare’s default free-zone RUM can inject its own beacon outside UK/EEA responses even when Pages analytics fields are empty. Keep it disabled so the published script set matches the approved build and measurement remains within the consent-based GA4 contract. See [Cloudflare’s RUM documentation](https://developers.cloudflare.com/speed/observatory/rum-beacon/). The live verifier must continue to reject unexpected scripts rather than accept that beacon. Existing CSP also excludes its script origin.

## Automatic static publication credentials

The monthly workflow uses a dedicated Cloudflare API token with **Account → Cloudflare Pages → Edit**, restricted to the intended Cloudflare account. Cloudflare’s available scope grants account-level Pages access; it cannot be restricted to this single project. The workflow explicitly selects `crime-compare`. It has no DNS, Registrar, billing or analytics permission.

Under GitHub **Settings → Secrets and variables → Actions**, configure:

| Kind | Name | Value |
|---|---|---|
| Repository secret | `CLOUDFLARE_API_TOKEN` | Dedicated Pages deployment token |
| Repository secret | `CLOUDFLARE_ACCOUNT_ID` | Existing Cloudflare account identifier |
| Repository variable | `CLOUDFLARE_PAGES_PROJECT` | `crime-compare` |

Set the Pages project variable last, after both encrypted secrets are present; this enables scheduled static uploads without interrupting the original data-only route during setup. Keep the token out of the repository, logs, command history and browser bundle. Cloudflare scope is broader than one project, so treat workflow changes as access to the account’s Pages sites. Rotate or revoke it independently of other credentials. See [Cloudflare’s CI guide](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/).

A scheduled or requested publication fails before committing if deployment configuration is missing. It uploads only after validation and a verified build. A failed upload leaves the preceding Cloudflare deployment available; the interactive app may already see the complete newly committed public data snapshot. If live verification fails, inspect the deployment before retrying, and use [Cloudflare rollback](https://developers.cloudflare.com/pages/configuration/rollbacks/) for an incorrect app release. Run the job again to repair a publication interrupted after the data commit.

The monthly schedule and standard public GitHub runner add no paid service. The `politicians.compare` repository and deployment are unchanged. Do not copy its credentials into this repository.

## Optional GA4 code publication

Crime.compare has its own [GA4 property and saved Advertiser audience overview](https://analytics.google.com/analytics/web/#/a368143065p560206660/reports/reportinghub), separate from politicians.compare. The controller and privacy notice were deployed in release `a7ff826`, Cloudflare deployment `77451b43`, with [CI run 39810368507](https://github.com/shamusj-create/crime-compare/actions/runs/39810368507) passing. After correcting Google's saved stream settings, fresh live tests verified consent-gated transport, sanitized manual views and cross-host withdrawal. The first complete measurement day is 23 October 2026; later report periods still require collection-health checks. The [measurement release record](../docs/ga4-measurement-release-2026-10-22.md) records the evidence. The [private report-pack guide](../docs/analytics-advertiser-reporting.md) covers on-demand reports; it adds no scheduled service or publication step.

The controller requires permission, provides equally weighted allow/refuse choices and later withdrawal, and uses generic page addresses without searches, query parameters or fragments. The public privacy notice and footer describe the optional collection. CSP retains the existing `raw.githubusercontent.com` connection used for validated monthly data. The controller uses an essential shared preference cookie for apex/`www`, with same-origin storage events and one-second active-tab checks; browser timer delays and asynchronous loading require explicit withdrawal tests on both hosts.

Treat Google's stream configuration as a separate release gate. `send_page_view: false` suppresses the configuration page view but does not stop Enhanced Measurement history events. Google documents the separate [browser-history measurement setting](https://developers.google.com/analytics/devguides/collection/ga4/views#disable_page_changes_based_on_browser_history_events). Offline controller tests cannot verify that remote setting.

1. In property `560206660`, open web stream `16182898408`. Disable all Enhanced Measurement interactions and uncheck advanced **Page changes based on browser history events**; save the configuration, then turn the Enhanced Measurement master off.
2. Fully reload the stream settings and confirm the saved master and interaction/history settings remain off. Check that no unintended connected site tags are present. Do not rely on a toggle changed during stream creation.
3. Start a fresh, cache-disabled production session with the owner/test marker set before allowing analytics. Inspect every Google collection payload while changing crime type, search, profile and comparison source/geography. Require only approved generic paths and titles, with no query strings, individual selections or duplicate filter views. A 204 response alone does not pass this check.
4. Verify refusal, reload and post-acceptance withdrawal, including shared-host propagation and cookie removal. Record the evidence and actual first complete measurement day in the release record before describing collection as verified.

Publish future analytics changes as app-code releases using the procedure above, preserving the existing statistics, manifests and `refresh-status.json` bytes. The initial analytics release changed no files under `public/data`. It required no data regeneration, Google credential in GitHub Actions or change to the monthly refresh. Standard GA4 and the existing static hosting add no paid subscription or runtime service to this setup.

## Attach crime.compare to Pages

The free `*.pages.dev` address remains available. The [Cloudflare domain record](domain-research.md) records the successful US$25.20 one-year registration and current US$25.20/year auto-renew quote. Apex and `www` Pages associations and HTTPS are verified, with the apex as the canonical URL.

After registration succeeds, open **Workers & Pages → crime-compare → Custom domains → Set up a custom domain** and enter `crime.compare` there first. The apex zone must be in the same Cloudflare account as Pages. Cloudflare Registrar uses Cloudflare authoritative nameservers, so follow the Pages dashboard's DNS confirmation. See [Cloudflare's custom-domain guide](https://developers.cloudflare.com/pages/configuration/custom-domains/).

For future hostname changes, verify HTTPS, the interface, remote-data hashes/fallback and source-check status after TLS becomes active. The canonical link, Open Graph URL, `robots.txt` and `sitemap.xml` are deployed for `https://crime.compare/` in release `17f803a`.
