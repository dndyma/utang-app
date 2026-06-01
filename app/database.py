from __future__ import annotations

import csv
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .time_utils import now_bangkok_jakarta, today_bangkok_jakarta


APP_NAME = "UtangApp"


@dataclass(frozen=True)
class DebtRecord:
    id: int
    kind: str
    person: str
    amount: int
    due_date: str
    status: str
    notes: str
    created_at: str
    updated_at: str


def get_default_db_path() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        data_dir = Path(local_app_data) / APP_NAME
    else:
        data_dir = Path.home() / f".{APP_NAME.lower()}"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "utang.db"


class DebtDatabase:
    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or get_default_db_path()
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.migrate()

    def migrate(self) -> None:
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS debts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL CHECK (kind IN ('Utang', 'Piutang')),
                person TEXT NOT NULL,
                amount INTEGER NOT NULL CHECK (amount >= 0),
                due_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('Belum Lunas', 'Lunas')),
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def add_record(
        self,
        *,
        kind: str,
        person: str,
        amount: int,
        due_date: str,
        status: str,
        notes: str,
    ) -> int:
        now = now_bangkok_jakarta().isoformat(timespec="seconds")
        cursor = self.connection.execute(
            """
            INSERT INTO debts (kind, person, amount, due_date, status, notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (kind, person, amount, due_date, status, notes, now, now),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def update_record(
        self,
        record_id: int,
        *,
        kind: str,
        person: str,
        amount: int,
        due_date: str,
        status: str,
        notes: str,
    ) -> None:
        now = now_bangkok_jakarta().isoformat(timespec="seconds")
        self.connection.execute(
            """
            UPDATE debts
            SET kind = ?, person = ?, amount = ?, due_date = ?, status = ?, notes = ?, updated_at = ?
            WHERE id = ?
            """,
            (kind, person, amount, due_date, status, notes, now, record_id),
        )
        self.connection.commit()

    def delete_record(self, record_id: int) -> None:
        self.connection.execute("DELETE FROM debts WHERE id = ?", (record_id,))
        self.connection.commit()

    def toggle_status(self, record_id: int) -> None:
        row = self.connection.execute(
            "SELECT status FROM debts WHERE id = ?",
            (record_id,),
        ).fetchone()
        if row is None:
            return
        next_status = "Belum Lunas" if row["status"] == "Lunas" else "Lunas"
        self.connection.execute(
            "UPDATE debts SET status = ?, updated_at = ? WHERE id = ?",
            (next_status, now_bangkok_jakarta().isoformat(timespec="seconds"), record_id),
        )
        self.connection.commit()

    def list_records(
        self,
        *,
        query: str = "",
        kind: str = "Semua",
        status: str = "Semua",
    ) -> list[DebtRecord]:
        clauses: list[str] = []
        values: list[str] = []

        if query.strip():
            clauses.append("(person LIKE ? OR notes LIKE ?)")
            pattern = f"%{query.strip()}%"
            values.extend([pattern, pattern])
        if kind != "Semua":
            clauses.append("kind = ?")
            values.append(kind)
        if status != "Semua":
            clauses.append("status = ?")
            values.append(status)

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self.connection.execute(
            f"""
            SELECT id, kind, person, amount, due_date, status, notes, created_at, updated_at
            FROM debts
            {where_sql}
            ORDER BY status ASC, due_date ASC, id DESC
            """,
            values,
        ).fetchall()
        return [DebtRecord(**dict(row)) for row in rows]

    def get_summary(self) -> dict[str, int]:
        rows = self.connection.execute(
            """
            SELECT kind, status, COALESCE(SUM(amount), 0) AS total, COUNT(*) AS count
            FROM debts
            GROUP BY kind, status
            """
        ).fetchall()
        summary = {
            "utang_open": 0,
            "piutang_open": 0,
            "paid_total": 0,
            "open_count": 0,
            "due_count": 0,
        }
        for row in rows:
            key = str(row["kind"]).lower()
            if row["status"] == "Belum Lunas":
                summary[f"{key}_open"] = int(row["total"])
                summary["open_count"] += int(row["count"])
            else:
                summary["paid_total"] += int(row["total"])

        today = today_bangkok_jakarta()
        due_row = self.connection.execute(
            """
            SELECT COUNT(*) AS count
            FROM debts
            WHERE status = 'Belum Lunas' AND due_date <= ?
            """,
            (today,),
        ).fetchone()
        summary["due_count"] = int(due_row["count"] if due_row else 0)
        return summary

    def export_csv(self, target_path: Path, records: Iterable[DebtRecord]) -> None:
        with target_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "ID",
                    "Tipe",
                    "Nama",
                    "Jumlah",
                    "Jatuh Tempo",
                    "Status",
                    "Catatan",
                    "Dibuat",
                    "Diubah",
                ]
            )
            for record in records:
                writer.writerow(
                    [
                        record.id,
                        record.kind,
                        record.person,
                        record.amount,
                        record.due_date,
                        record.status,
                        record.notes,
                        record.created_at,
                        record.updated_at,
                    ]
                )
