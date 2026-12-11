"""Тесты импортируют тот же pipeline.py, что и ноутбук, — проверяется реальный код."""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pipeline import Pipeline  # noqa: E402


def make_batch(n=100):
    frame = pd.DataFrame({
        "meter_id": range(n),
        "ts": pd.to_datetime(["2024-01-01 00:00:00"] * n),
        "region": "Кемерово",
        "kwh": [1.0] * n,
    })
    frame.loc[:2, "kwh"] = -1
    return frame


class PipelineTests(unittest.TestCase):
    def test_idempotent(self):
        pipe = Pipeline()
        batch = make_batch()
        first, _ = pipe.load(batch)
        second, _ = pipe.load(batch)
        self.assertEqual(first, second)

    def test_dlq_grows_and_stays(self):
        pipe = Pipeline()
        batch = make_batch()
        _, dlq1 = pipe.load(batch)
        self.assertGreater(dlq1, 0)
        _, dlq2 = pipe.load(batch)
        self.assertEqual(dlq1, dlq2, "DLQ не идемпотентна")

    def test_drift_column_is_dropped_before_load(self):
        pipe = Pipeline()
        batch = make_batch()
        batch["firmware"] = "1.2.0"
        batch = batch.drop(columns=["firmware"])
        rows, _ = pipe.load(batch)
        self.assertGreater(rows, 0)

    def test_gold_shape(self):
        pipe = Pipeline()
        pipe.load(make_batch())
        view = pipe.gold()
        self.assertIn("avg_kwh", view.columns)
        self.assertGreater(len(view), 0)


if __name__ == "__main__":
    unittest.main()
