"""Ночной ELT: серебро, DLQ и золотая витрина. Один модуль для ноутбука и тестов."""

import hashlib

import duckdb
import pandas as pd


def key_of(frame):
    """Идемпотентный ключ: счётчик и час. Повтор того же часа затирает строку, а не добавляет её."""
    return [
        hashlib.md5(f"{int(m)}|{pd.Timestamp(t).isoformat()}".encode()).hexdigest()
        for m, t in zip(frame["meter_id"], frame["ts"])
    ]


def split_quality(frame):
    good = frame["kwh"].notna() & (frame["kwh"] >= 0) & (frame["kwh"] <= 50)
    return frame.loc[good].copy(), frame.loc[~good].copy()


class Pipeline:
    """Состояние ночного прогона: серебро, DLQ и витрина поверх серебра."""

    def __init__(self):
        self.silver = pd.DataFrame()
        self.dlq = pd.DataFrame()

    def load(self, batch):
        """UPSERT по идемпотентному ключу: повтор батча не меняет ни серебро, ни DLQ."""
        batch = batch.copy()
        batch["idempotency_key"] = key_of(batch)
        good, bad = split_quality(batch)
        self.dlq = pd.concat([self.dlq, bad], ignore_index=True).drop_duplicates("idempotency_key", keep="last")
        self.silver = pd.concat([self.silver, good], ignore_index=True).drop_duplicates("idempotency_key", keep="last")
        return len(self.silver), len(self.dlq)

    def gold(self):
        con = duckdb.connect()
        con.register("silver", self.silver)
        return con.execute(
            "SELECT region, hour(ts) AS hour, count(*) n, avg(kwh) avg_kwh FROM silver GROUP BY 1, 2"
        ).df()
