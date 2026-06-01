from __future__ import annotations

from datetime import datetime, timedelta, timezone


BANGKOK_JAKARTA_TZ = timezone(timedelta(hours=7), "UTC+7")
DAY_NAMES = [
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu",
]
MONTH_NAMES = [
    "",
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
]


def now_bangkok_jakarta() -> datetime:
    return datetime.now(BANGKOK_JAKARTA_TZ)


def today_bangkok_jakarta() -> str:
    return now_bangkok_jakarta().date().isoformat()


def format_bangkok_jakarta_clock() -> str:
    now = now_bangkok_jakarta()
    day_name = DAY_NAMES[now.weekday()]
    month_name = MONTH_NAMES[now.month]
    return (
        f"{day_name}, {now.day:02d} {month_name} {now.year} "
        f"{now:%H:%M:%S} Bangkok/Jakarta (UTC+7)"
    )
