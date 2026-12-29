"""Offline regression tests for the gate. Synthetic TRX data stays in a temporary directory."""
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

from check_catalog import load_ledger, RULES, validate
from check_required_cases import match_cases, read_trx, TrxError
from check_scope import matches, records_lane
from generate_report import build_summary, CHECKS, markdown, metrics, page


def fixture(path, tests):
    root = ET.Element("TestRun", xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010")
    definitions = ET.SubElement(root, "TestDefinitions")
    results = ET.SubElement(root, "Results")
    for n, (full_name, outcome) in enumerate(tests):
        cls, method = full_name.rsplit(".", 1)
        unit = ET.SubElement(definitions, "UnitTest", id=str(n))
        ET.SubElement(unit, "TestMethod", className=cls, name=method)
        ET.SubElement(results, "UnitTestResult", testId=str(n), outcome=outcome, testName="display only")
    path.parent.mkdir(exist_ok=True)
    ET.ElementTree(root).write(path)


class GateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.rules = json.loads((RULES / "catalog.json").read_text())
        self.ledger = load_ledger()
        self.http = [(c["test"], "Passed") for c in self.ledger if c["id"] != "R02-03"]
        self.db = [(c["test"], "Passed") for c in self.ledger if c["id"] == "R02-03"]

    def test_ledger_rejects_duplicates_skips_and_missing(self):
        path = self.folder / "suite.trx"
        for replacement, expected in (([], "MISSING"), ([self.http[0]] * 2, "REJECT"),
                                      ([(self.http[0][0], "NotExecuted")], "SKIP"),
                                      ([(self.http[0][0], "Failed")], "REJECT"),
                                      ([("Other.Namespace." + self.http[0][0], "Passed")], "MISSING")):
            with self.subTest(expected=expected):
                fixture(path, replacement + self.http[1:] + self.db)
                cases = match_cases(self.ledger, read_trx(path))
                self.assertEqual(cases[0]["status"], expected)

    def test_empty_missing_and_malformed_trx(self):
        path = self.folder / "empty.trx"
        with self.assertRaises(TrxError):
            read_trx(path)
        fixture(path, [])
        with self.assertRaises(TrxError):
            read_trx(path)
        path.write_text("<invalid")
        with self.assertRaises(TrxError):
            read_trx(path)

    def test_catalog(self):
        validate(self.rules)
        for field, value in (("why", "  "), ("evidence", ["missing.txt"]), ("requiredCases", []),
                             ("id", "R-02"), ("status", "approved")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate([{**self.rules[0], field: value}, *self.rules[1:]])

    def test_globs(self):
        for filename in ("X.cs", "Data/X.cs", "a/b/X.cs"):
            self.assertTrue(matches("src/FixRequestApi/" + filename, "src/FixRequestApi/**/*.cs"))
        for filename in ("X.csproj", "Data/X.cs.txt", "Data/X.CS"):
            self.assertFalse(matches("src/FixRequestApi/" + filename, "src/FixRequestApi/**/*.cs"))

    def scope_policy(self):
        return json.loads((RULES / "change-scope.json").read_text())

    def test_records_lane_final_approval(self):
        changes = {"evidence/decisions/final-approval.md"}
        self.assertTrue(records_lane(self.scope_policy(), changes)[0])

    def test_records_lane_masking_and_review(self):
        changes = {"evidence/first-run/normal/unit.xml", "evidence/masking-record-20261229.md",
                   "evidence/independent-reviews/gate2-rereview.md"}
        self.assertTrue(records_lane(self.scope_policy(), changes)[0])

    def test_records_lane_report_with_decision(self):
        changes = {"reports/latest/index.html", "evidence/decisions/change-scope.md"}
        self.assertTrue(records_lane(self.scope_policy(), changes)[0])

    def test_records_lane_rejects_implementation(self):
        changes = {"evidence/decisions/x.md", "src/FixRequestApi/Program.cs"}
        self.assertFalse(records_lane(self.scope_policy(), changes)[0])

    def test_records_lane_rejects_report_alone(self):
        changes = {"reports/latest/index.html"}
        self.assertFalse(records_lane(self.scope_policy(), changes)[0])

    def test_records_lane_rejects_tool(self):
        changes = {"tools/check_scope.py", "evidence/decisions/x.md"}
        self.assertFalse(records_lane(self.scope_policy(), changes)[0])

    def test_records_lane_undefined(self):
        policy = self.scope_policy()
        del policy["recordsLane"]
        self.assertFalse(records_lane(policy, {"evidence/decisions/final-approval.md"})[0])

    def test_records_lane_rejects_symlink(self):
        changes = {"evidence/decisions/x.md"}
        self.assertFalse(records_lane(self.scope_policy(), changes, linked=changes)[0])

    def test_records_lane_rejects_empty_changes(self):
        self.assertFalse(records_lane(self.scope_policy(), set())[0])

    def summarize(self):
        with patch("generate_report.git", return_value=""), patch("generate_report.resolve", return_value="1" * 40):
            return build_summary(self.folder, "0" * 40, self.rules)

    def test_no_evidence_never_passes(self):
        result = self.summarize()
        self.assertEqual(result["verdict"], "ERROR")
        for section in ("rules", "checks", "gates"):
            self.assertTrue(all(item["detail"].strip() for item in result[section]))
        self.assertTrue(all(s["total"] is None for s in result["suites"]))
        self.assertNotIn("全必須ケース合格", page(result, self.rules))

    def test_summary_rechecks_actual_results(self):
        for step in CHECKS:
            (self.folder / f"{step}.json").write_text('{"status":"PASS"}')
        fixture(self.folder / "unit/unit.trx", [("Unit.Example", "Passed")])
        fixture(self.folder / "acceptance/acceptance.trx", self.http)
        self.assertEqual(self.summarize()["verdict"], "ERROR")
        fixture(self.folder / "database/database.trx", self.db)
        result = self.summarize()
        self.assertEqual(result["verdict"], "PASS")
        for metric, _ in metrics(result):
            self.assertIn(metric, page(result, self.rules))
            self.assertIn(metric, markdown(result))
        index = next(i for i, (test, _) in enumerate(self.http) if "R03_01" in test)
        self.http[index] = self.http[index][0], "Failed"
        fixture(self.folder / "acceptance/acceptance.trx", self.http)
        result = self.summarize()
        self.assertEqual(result["verdict"], "REJECT")
        self.assertIn("R03-01 REJECT", page(result, self.rules))


if __name__ == "__main__":
    unittest.main()
