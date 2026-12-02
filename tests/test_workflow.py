from __future__ import annotations

import unittest

from src.common import ROOT


class WorkflowTests(unittest.TestCase):
    def test_generation_workflow_diagnoses_and_skips_default_same_day_append(self) -> None:
        workflows = ROOT / ".github" / "workflows"
        trigger = (workflows / "generate-daily-v2.yml").read_text(encoding="utf-8")
        workflow = (workflows / "publish-issue.yml").read_text(encoding="utf-8")

        self.assertIn('cron: "7 0-23/3 * * *"', trigger)
        self.assertIn('cron: "37 1-23/3 * * *"', trigger)
        self.assertIn("workflow_dispatch:", trigger)
        self.assertIn("for status in in_progress waiting", trigger)
        self.assertIn("if: needs.check-overlap.outputs.busy == 'false'", trigger)
        self.assertIn("uses: ./.github/workflows/publish-issue.yml", trigger)
        self.assertNotIn("\nconcurrency:", trigger)
        self.assertIn("group: daily-content-generation\n      cancel-in-progress: false", trigger)
        overlap_job, publish_job = trigger.split("  publish:", maxsplit=1)
        self.assertNotIn("OPENAI_API_KEY", overlap_job)
        self.assertIn("OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}", publish_job)

        self.assertIn("workflow_call:", workflow)
        self.assertIn("EVENT_SCHEDULE: ${{ github.event.schedule || '' }}", workflow)
        self.assertIn("WORKFLOW_REF: ${{ github.workflow_ref }}", workflow)
        self.assertIn("WORKFLOW_SHA: ${{ github.workflow_sha }}", workflow)
        self.assertIn('default: "0"', workflow)
        self.assertIn('should_generate: ${{ steps.decision.outputs.should_generate }}', workflow)
        self.assertIn("already exists and no append was requested", workflow)
        self.assertIn("if: needs.inspect-trigger.outputs.should_generate == 'true'", workflow)

        _, jobs = workflow.split("\njobs:\n", maxsplit=1)
        inspection_job, generation_job = jobs.split("  generate-and-build:", maxsplit=1)
        self.assertIn("  inspect-trigger:", inspection_job)
        self.assertIn("ref: ${{ github.ref }}", inspection_job)
        self.assertIn("ref: ${{ needs.inspect-trigger.outputs.checkout_sha }}", generation_job)
        self.assertNotIn("OPENAI_API_KEY", inspection_job)
        self.assertIn("OPENAI_API_KEY", generation_job)
        self.assertIn("OPENAI_MODEL: gpt-6-luna", generation_job)
        self.assertNotIn("vars.OPENAI_MODEL", generation_job)


if __name__ == "__main__":
    unittest.main()
