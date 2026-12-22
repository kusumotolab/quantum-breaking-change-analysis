"""Check the mining inputs against the published records without fetching repositories."""
import unittest
from pathlib import Path

import pandas as pd

import fetch_history
import harness
import pilot
import publish
import pypi
import replay
import review
import run_all
import trees
import triage
import windows

MINING = Path(__file__).resolve().parent
RECORDS = MINING / "records"


class MiningInputs(unittest.TestCase):
    def test_population(self):
        expected = pd.read_csv(RECORDS / "population.csv")
        actual = fetch_history.population().reset_index(drop=True)
        pd.testing.assert_frame_equal(actual, expected)

    def test_library_modules(self):
        projects = set(pd.read_csv(RECORDS / "population.csv")["project"])
        self.assertEqual(set(harness.MODULES), projects)
        for project in projects:
            with self.subTest(project=project):
                self.assertEqual(sorted(set(windows.trees_modules(project))), harness.MODULES[project])

    def test_rq1_mentions(self):
        candidates = pd.read_csv(RECORDS / "triage.csv", keep_default_na=False)
        verdicts = pd.read_csv(RECORDS / "verdicts.csv", keep_default_na=False, index_col="id")
        for row in candidates.itertuples():
            if row.name:
                with self.subTest(window=row.id):
                    v = verdicts.loc[row.id]
                    actual = triage.rq1_mentions(v.project, v.old_version, v.new_version, row.name)
                    self.assertEqual(actual, row.rq1)

    def test_shared_paths(self):
        benchmark = MINING.parent
        work = benchmark.parent.parent / "rq3_work"
        self.assertEqual(publish.BENCH, benchmark)
        self.assertEqual(pilot.ROOT / "migration_benchmark", benchmark)
        self.assertTrue((benchmark / "index.csv").is_file())
        self.assertEqual(fetch_history.DEFAULT_WORK, work)
        self.assertEqual(pilot.OUT.parent, work)
        self.assertEqual(pypi.CACHE, work / "pypi")
        for module in (harness, publish, replay, review, run_all, trees, triage, windows):
            with self.subTest(module=module.__name__):
                self.assertEqual(module.WORK, work)


if __name__ == "__main__":
    unittest.main()
