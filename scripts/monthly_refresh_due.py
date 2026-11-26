"""Skip a scheduled attempt when this cycle is already verified in production."""

import argparse
from datetime import UTC, datetime, timedelta
import json
import os
import re
import subprocess
from urllib.request import Request, urlopen


STATUS_PATH = "/data/refresh-status.json"
SOURCE_CHECK_STEP = "Record the successful source check separately from the crime period"
COMMIT_STEP = "Commit only verified publication data and discovery manifest"
PUBLICATION_STEPS = {
    "Publish the verified directory to Cloudflare Pages",
    "Verify the exact JSON files served by the new deployment",
    "Verify crawlable pages and metadata",
}


def timestamp(value):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("Expected a timezone-aware timestamp")
    return parsed.astimezone(UTC)


def cycle_start(now):
    now = now.astimezone(UTC)
    start = now.replace(day=5, hour=12, minute=17, second=0, microsecond=0)
    if now >= start:
        return start
    previous_month = start.replace(day=1) - timedelta(days=1)
    return previous_month.replace(day=5)


def read_status(url):
    request = Request(url, headers={
        "Cache-Control": "no-cache",
        "User-Agent": "Mozilla/5.0 CrimeCompareDiscoveryVerification/1.0",
    })
    try:
        with urlopen(request, timeout=15) as response:
            return json.load(response)
    except (OSError, ValueError):
        return None


def current_check(status, now):
    if not isinstance(status, dict) or status.get("schemaVersion") != 1:
        return None
    if status.get("result") not in ("updated", "unchanged"):
        return None
    for key in ("datasetSha256", "monthlyDatasetSha256"):
        if not re.fullmatch(r"[a-f0-9]{64}", str(status.get(key))):
            return None
    try:
        checked_at = timestamp(status["checkedAt"])
    except (KeyError, TypeError, ValueError):
        return None
    return checked_at if cycle_start(now) <= checked_at <= now else None


def verified_job(job, checked_at, publish):
    if job["conclusion"] != "success":
        return False
    steps = {step["name"]: step for step in job["steps"] if step["conclusion"] == "success"}
    required = {SOURCE_CHECK_STEP, COMMIT_STEP}
    if publish:
        required.update(PUBLICATION_STEPS)
    if not required.issubset(steps):
        return False
    check = steps[SOURCE_CHECK_STEP]
    return timestamp(check["started_at"]) <= checked_at <= timestamp(check["completed_at"])


def github_api(endpoint, *fields):
    args = ["gh", "api", "--method", "GET", endpoint]
    for field in fields:
        args.extend(("-f", field))
    return json.loads(subprocess.check_output(args, timeout=25))


def verified_run(repository, branch, checked_at, publish):
    actions = f"repos/{repository}/actions"
    history = github_api(
        f"{actions}/workflows/refresh-data.yml/runs",
        f"branch={branch}", "status=success", "per_page=100",
        f"created=<={checked_at.isoformat().replace('+00:00', 'Z')}",
    )
    for run in history["workflow_runs"]:
        if run["conclusion"] != "success" or timestamp(run["updated_at"]) < checked_at:
            continue
        attempt = f"{actions}/runs/{run['id']}/attempts/{run['run_attempt']}"
        if any(verified_job(job, checked_at, publish) for job in github_api(f"{attempt}/jobs")["jobs"]):
            return run["id"]
    return None


def completed_refresh(repository, branch, publish, now):
    remote = f"https://raw.githubusercontent.com/{repository}/{branch}/public"
    status = read_status(remote + STATUS_PATH)
    checked_at = current_check(status, now)
    if checked_at is None:
        return None
    if publish and read_status("https://crime.compare" + STATUS_PATH) != status:
        return None
    return verified_run(repository, branch, checked_at, publish)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--publish", action="store_true", help="Require a verified Cloudflare deployment")
    args = parser.parse_args()

    run = completed_refresh(args.repository, args.branch, args.publish, datetime.now(UTC))

    if run:
        print(f"This cycle is already verified by refresh run {run}. Skipping the retry.")
    else:
        print("No matching verified refresh for this cycle. Continuing with the monthly update.")
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as stream:
            print(f"already-complete={'true' if run else 'false'}", file=stream)


if __name__ == "__main__":
    main()
