from datetime import datetime, UTC
import unittest
from unittest.mock import patch

import monthly_refresh_due as guard


NOW = datetime(2026, 12, 6, 6, 47, tzinfo=UTC)
STATUS = {
    "schemaVersion": 1,
    "checkedAt": "2026-12-05T12:20:00+00:00",
    "result": "unchanged",
    "datasetSha256": "a" * 64,
    "monthlyDatasetSha256": "b" * 64,
}
REPOSITORY = "shamusj-create/crime-compare"


def successful_job():
    return {
        "conclusion": "success",
        "steps": [
            {
                "name": name,
                "conclusion": "success",
                "started_at": "2026-12-05T12:20:00Z",
                "completed_at": "2026-12-05T12:20:01Z",
            }
            for name in [guard.SOURCE_CHECK_STEP, guard.COMMIT_STEP, *sorted(guard.PUBLICATION_STEPS)]
        ],
    }


class MonthlyRefreshDueTests(unittest.TestCase):
    def test_cycle_rolls_at_primary_slot_in_utc(self):
        before = guard.timestamp("2027-01-05T12:16:59Z")
        primary = guard.timestamp("2027-01-05T12:17:00Z")
        self.assertEqual(guard.cycle_start(before), guard.timestamp("2026-12-05T12:17:00Z"))
        self.assertEqual(guard.cycle_start(primary), primary)

    def test_previous_cycle_future_and_malformed_statuses_cannot_stop_retry(self):
        for change in (
            {"checkedAt": "2026-12-05T12:16:59Z"},
            {"checkedAt": "2026-12-06T06:47:01Z"},
            {"checkedAt": "2026-12-05T12:20:00"},
            {"monthlyDatasetSha256": "invalid"},
            {"result": "failed"},
        ):
            with self.subTest(change=change):
                self.assertIsNone(guard.current_check(STATUS | change, NOW))

    def test_verified_publication_of_unchanged_figures_stops_retry(self):
        job = successful_job()
        checked_at = guard.current_check(STATUS, NOW)
        self.assertIsNotNone(checked_at)
        self.assertTrue(guard.verified_job(job, checked_at, publish=True))

    def test_nonpublishing_no_op_and_failed_verification_do_not_count(self):
        checked_at = guard.timestamp(STATUS["checkedAt"])
        job = successful_job()
        for step in job["steps"]:
            if step["name"] in guard.PUBLICATION_STEPS:
                step["conclusion"] = "skipped"
        self.assertTrue(guard.verified_job(job, checked_at, publish=False))
        self.assertFalse(guard.verified_job(job, checked_at, publish=True))
        self.assertFalse(guard.verified_job({"conclusion": "success", "steps": []}, checked_at, publish=True))
        self.assertFalse(guard.verified_job(successful_job() | {"conclusion": "failure"}, checked_at, publish=True))

    def test_previous_success_cannot_cover_a_later_unverified_source_check(self):
        unrelated = guard.timestamp("2026-12-05T19:22:00Z")
        self.assertFalse(guard.verified_job(successful_job(), unrelated, publish=True))

    @patch("monthly_refresh_due.verified_run")
    @patch("monthly_refresh_due.read_status")
    def test_stale_or_missing_cloudflare_copy_keeps_retry_due(self, read_status, verified_run):
        for live in (None, STATUS | {"checkedAt": "2026-11-05T12:20:00Z"}):
            with self.subTest(live=live):
                read_status.side_effect = [STATUS, live]
                self.assertIsNone(guard.completed_refresh(REPOSITORY, "main", True, NOW))
        verified_run.assert_not_called()

    @patch("monthly_refresh_due.github_api")
    @patch("monthly_refresh_due.read_status", return_value=STATUS)
    def test_matching_live_status_needs_successful_history(self, _read_status, github_api):
        run = {"id": 1234, "run_attempt": 1, "conclusion": "success", "updated_at": "2026-12-05T12:23:00Z"}
        github_api.side_effect = [{"workflow_runs": [run]}, {"jobs": [successful_job()]}]
        self.assertEqual(guard.completed_refresh(REPOSITORY, "main", True, NOW), 1234)
        self.assertIn("status=success", github_api.call_args_list[0].args)
        self.assertTrue(github_api.call_args.args[0].endswith("/runs/1234/attempts/1/jobs"))


if __name__ == "__main__":
    unittest.main()
