#!/usr/bin/env python3
"""Synthetic tests for the X1 battle-sweep message catalogue."""

import csv
import tempfile
from pathlib import Path

from x1_battle_texts import (
    BATTLE_TEXT_FIELDS,
    BATTLE_TEXT_SUMMARY_FIELDS,
    write_battle_texts_csv,
)


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main():
    displayed = "First, displayed\\nmessage"
    long_displayed = "L" * 260
    battles = [
        {"id": "1.2", "think": 1, "set": 2, "field_map": 36, "stage": 1},
        {"id": "2.0", "think": 2, "set": 0, "field_map": 105, "stage": 3},
    ]
    records = [
        {
            "id": "1.2",
            "outcome": "ok",
            "report": {"battle": {
                "id": "1.2", "think": 1, "set": 2, "map": 1,
                "outcome": "won", "messages": 5,
                "texts": [displayed, long_displayed],
                "text_byte_lengths": [len(displayed.encode("utf-8")), len(long_displayed)],
                "text_truncated_flags": [0, 1],
                "texts_truncated": 1,
                "text_events_dropped": 2,
            }},
        },
        {"id": "3.0", "outcome": "no_device", "report": None},
        {
            "id": "2.0",
            "outcome": "fault",
            "report": {"battle": {
                "id": "2.0", "think": 2, "set": 0, "map": 3,
                "outcome": "turn_limit", "messages": 2,
                "texts": [displayed],
            }},
        },
    ]

    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "battle-texts.csv"
        count = write_battle_texts_csv(output, records, battles)
        rows = read_rows(output)
        summary = read_rows(Path(directory) / "battle-texts-summary.csv")
        check(count == 3 and len(rows) == 3, "one row is emitted for each unique text in each battle")
        check(rows[0]["battle_id"] == "1.2" and rows[0]["message_index"] == "1",
              "battle order and first-seen message order are preserved")
        check(rows[0]["field_map"] == "36" and rows[0]["stage"] == "1",
              "the text retains both its field-map and battle-stage provenance")
        check(rows[0]["outcome"] == "won" and rows[0]["message_events"] == "5",
              "runtime battle outcome and total message-event count are included")
        check(rows[0]["text"] == displayed,
              "CSV quoting preserves commas and embedded line breaks")
        check(rows[1]["unique_text_count"] == "2" and rows[1]["message_index"] == "2",
              "the report's per-battle unique-text order and count are preserved")
        check(rows[1]["text_bytes"] == "260" and rows[1]["text_truncated"] == "yes",
              "the catalogue exposes the full source length and marks a truncated preview")
        check(rows[1]["texts_truncated"] == "1" and rows[1]["text_events_dropped"] == "2",
              "the catalogue exposes both truncation and text events lost to the unique-text cap")
        check(rows[0]["report_storage_complete"] == "no",
              "a capped or truncated report is never marked complete")
        check(rows[2]["battle_id"] == "2.0" and rows[2]["field_map"] == "105",
              "identical text in a different battle keeps separate provenance")
        check(rows[2]["text_truncated"] == "unknown" and rows[2]["report_storage_complete"] == "unknown",
              "older reports without capture metadata are marked unknown rather than assumed complete")

        check(len(summary) == 3 and summary[1]["battle_id"] == "3.0",
              "the summary retains battles that have no runtime report")
        check(summary[0]["unique_text_count"] == "2" and summary[0]["report_storage_complete"] == "no",
              "the summary records per-battle unique text and an incomplete storage gate")
        check(summary[1]["record_outcome"] == "no_device" and summary[1]["report_storage_complete"] == "unknown",
              "a battle with no report is explicit in the summary")
        check(summary[2]["report_storage_complete"] == "unknown",
              "legacy reports remain visible as unknown in the summary")

        empty_output = Path(directory) / "empty.csv"
        empty_count = write_battle_texts_csv(
            empty_output,
            [{"id": "3.0", "outcome": "no_device", "report": None}],
            battles,
        )
        empty_rows = read_rows(empty_output)
        empty_summary = read_rows(Path(directory) / "empty-summary.csv")
        check(empty_count == 0 and empty_rows == [],
              "runs without a battle report still produce a valid header-only text CSV")
        check(len(empty_summary) == 1 and empty_summary[0]["battle_id"] == "3.0",
              "the summary still records the run without a battle report")
        with open(empty_output, encoding="utf-8") as handle:
            check(handle.readline().strip() == ",".join(BATTLE_TEXT_FIELDS),
                  "the text CSV keeps the stable schema header")
        with open(Path(directory) / "empty-summary.csv", encoding="utf-8") as handle:
            check(handle.readline().strip() == ",".join(BATTLE_TEXT_SUMMARY_FIELDS),
                  "the summary CSV keeps the stable schema header")

    print("X1 battle text catalogue tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
