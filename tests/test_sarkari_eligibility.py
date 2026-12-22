import unittest

from sarkari_eligibility import SCHEMES, document_checklist, evaluate
from sarkari_eligibility.cli import DEMO_PROFILE, main


def by_id(results):
    return {r["id"]: r for r in results}


class EngineTests(unittest.TestCase):
    def test_at_least_12_schemes_encoded(self):
        self.assertGreaterEqual(len(SCHEMES), 12)
        self.assertEqual(len({s["id"] for s in SCHEMES}), len(SCHEMES))

    def test_demo_farmer_profile(self):
        r = by_id(evaluate(DEMO_PROFILE))
        self.assertEqual(r["pm_kisan"]["status"], "eligible")
        self.assertEqual(r["pmuy"]["status"], "eligible")
        self.assertEqual(r["sukanya"]["status"], "eligible")
        self.assertEqual(r["post_matric_sc"]["status"], "not_eligible")

    def test_age_limits(self):
        profile = {**DEMO_PROFILE, "age": 55}
        r = by_id(evaluate(profile))
        self.assertEqual(r["pmjjby"]["status"], "not_eligible")   # max 50
        self.assertEqual(r["pmsby"]["status"], "eligible")        # max 70
        self.assertEqual(r["apy"]["status"], "not_eligible")      # max 40

    def test_missing_answers_are_check_not_eligible(self):
        r = by_id(evaluate({"age": 30}))
        self.assertEqual(r["pmjdy"]["status"], "eligible")
        self.assertEqual(r["pmjjby"]["status"], "check")  # bank account unknown
        self.assertTrue(any(x["result"] == "unknown" for x in r["pmjjby"]["reasons"]))

    def test_any_of_criterion(self):
        woman = {**DEMO_PROFILE, "occupation": "entrepreneur", "category": "general"}
        self.assertEqual(by_id(evaluate(woman))["stand_up_india"]["status"], "eligible")
        man = {**woman, "gender": "male"}
        self.assertEqual(by_id(evaluate(man))["stand_up_india"]["status"], "not_eligible")
        sc_man = {**man, "category": "sc"}
        self.assertEqual(by_id(evaluate(sc_man))["stand_up_india"]["status"], "eligible")

    def test_every_result_has_reasons(self):
        for r in evaluate(DEMO_PROFILE):
            self.assertTrue(r["reasons"], r["id"])
            self.assertIn(r["status"], ("eligible", "check", "not_eligible"))

    def test_document_checklist_excludes_owned_and_ineligible(self):
        results = evaluate(DEMO_PROFILE)
        checklist = document_checklist(results, ["Aadhaar"])
        self.assertNotIn("Aadhaar", checklist)
        self.assertIn("Land records (khatauni)", checklist)       # PM-KISAN
        self.assertNotIn("Caste certificate", checklist)          # only ineligible schemes

    def test_no_invented_amounts_in_benefits(self):
        for s in SCHEMES:
            self.assertNotIn("₹", s["benefit"], s["id"])

    def test_cli_list_and_demo_run(self):
        self.assertEqual(main(["list"]), 0)
        self.assertEqual(main(["demo"]), 0)


if __name__ == "__main__":
    unittest.main()
