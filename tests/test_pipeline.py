# Проверки идемпотентности и DLQ. Данные синтетические, файлов источника нет.
import hashlib
import unittest
import pandas as pd


def load_twice(n=100):
    frame = pd.DataFrame({"meter_id": range(n), "ts": ["2024-01-01 00:00:00"] * n, "kwh": [1.0] * n})
    frame.loc[:2, "kwh"] = -1

    def once(state, batch):
        batch = batch.copy()
        batch["key"] = [hashlib.md5(f"{int(m)}|{t}".encode()).hexdigest() for m, t in zip(batch.meter_id, batch.ts)]
        good = batch[batch.kwh >= 0]
        bad = batch[batch.kwh < 0]
        state["silver"] = pd.concat([state["silver"], good]).drop_duplicates("key")
        state["dlq"] = pd.concat([state["dlq"], bad])

    state = {"silver": pd.DataFrame(), "dlq": pd.DataFrame()}
    once(state, frame)
    first = len(state["silver"])
    once(state, frame)
    return first, len(state["silver"]), len(state["dlq"])


class Pipeline(unittest.TestCase):
    def test_idempotent(self):
        first, second, _ = load_twice()
        self.assertEqual(first, second)

    def test_dlq(self):
        _, _, dlq = load_twice()
        self.assertGreater(dlq, 0)


if __name__ == "__main__":
    unittest.main()
