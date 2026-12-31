"""CSV exports of player-visible Think messages observed during an X1 battle sweep."""

import base64
import csv
import os

BATTLE_TEXT_FIELDS = (
    "battle_id",
    "think",
    "set",
    "field_map",
    "stage",
    "outcome",
    "message_index",
    "unique_text_count",
    "message_events",
    "text_bytes",
    "text_preview_bytes",
    "text_preview_hex",
    "text_preview_base64",
    "text_truncated",
    "texts_truncated",
    "text_events_dropped",
    "report_storage_complete",
    "text",
)

BATTLE_TEXT_SUMMARY_FIELDS = (
    "battle_id",
    "think",
    "set",
    "field_map",
    "stage",
    "record_outcome",
    "battle_outcome",
    "message_events",
    "unique_text_count",
    "texts_truncated",
    "text_events_dropped",
    "report_storage_complete",
)


def _metadata_state(battle):
    required = ("text_byte_lengths", "text_truncated_flags", "texts_truncated", "text_events_dropped")
    if not all(key in battle for key in required):
        return "unknown"
    return "yes" if not battle.get("texts_truncated") and not battle.get("text_events_dropped") else "no"


def _parallel_value(values, index):
    if isinstance(values, list) and index < len(values):
        return values[index]
    return ""


def write_battle_texts_csv(path, records, battles):
    """Write the observed text catalogue and a per-battle completeness summary.

    `records` is expected in the sweep's deterministic battle order. Texts are runtime
    messages that the tested execution actually opened; unexecuted conditional paths are
    not enumerated. The game's report stores at most 24 unique messages per battle and
    239 source bytes per message. The companion summary flags report overflow/truncation.
    Repeated text in different battles is kept because its provenance differs. The JSON writer
    escapes each source byte >= 0x80 as U+00XX; the text column is therefore a Latin-1 byte
    carrier, not a claim that the game used Unicode. Preview HEX and Base64 recover the exact
    stored bytes. If a row is truncated, those columns contain only the stored preview;
    text_bytes keeps the original full byte length.
    """
    path = os.fspath(path)
    definitions = {
        battle["id"]: battle
        for battle in battles
        if isinstance(battle, dict) and battle.get("id")
    }
    written = 0
    summary_path = os.path.splitext(path)[0] + "-summary.csv"
    with open(path, "w", newline="", encoding="utf-8") as handle, open(
        summary_path, "w", newline="", encoding="utf-8"
    ) as summary_handle:
        writer = csv.DictWriter(handle, fieldnames=BATTLE_TEXT_FIELDS)
        writer.writeheader()
        summary_writer = csv.DictWriter(summary_handle, fieldnames=BATTLE_TEXT_SUMMARY_FIELDS)
        summary_writer.writeheader()

        for record in records:
            if not isinstance(record, dict):
                continue
            report = record.get("report")
            battle = report.get("battle") if isinstance(report, dict) else None
            if not isinstance(battle, dict):
                battle = {}
            battle_id = battle.get("id") or record.get("id", "")
            definition = definitions.get(battle_id, {})
            texts = battle.get("texts")
            valid_texts = [value for value in texts if isinstance(value, str)] if isinstance(texts, list) else []
            storage_complete = _metadata_state(battle) if battle else "unknown"

            summary_writer.writerow({
                "battle_id": battle_id,
                "think": battle.get("think", definition.get("think", "")),
                "set": battle.get("set", definition.get("set", "")),
                "field_map": definition.get("field_map", ""),
                "stage": battle.get("map", definition.get("stage", "")),
                "record_outcome": record.get("outcome", ""),
                "battle_outcome": battle.get("outcome", ""),
                "message_events": battle.get("messages", ""),
                "unique_text_count": len(valid_texts) if battle else "",
                "texts_truncated": battle.get("texts_truncated", ""),
                "text_events_dropped": battle.get("text_events_dropped", ""),
                "report_storage_complete": storage_complete,
            })

            if not isinstance(texts, list):
                continue
            lengths = battle.get("text_byte_lengths")
            truncated_flags = battle.get("text_truncated_flags")
            for index, value in enumerate(texts):
                if not isinstance(value, str):
                    continue
                length = _parallel_value(lengths, index)
                flag = _parallel_value(truncated_flags, index)
                text_truncated = "unknown" if flag == "" else ("yes" if bool(flag) else "no")
                # zreport maps each source byte to the same U+00XX code point in JSON.
                # Latin-1 encoding reverses that carrier exactly, including control bytes.
                preview_bytes = value.encode("latin-1")
                writer.writerow({
                    "battle_id": battle_id,
                    "think": battle.get("think", definition.get("think", "")),
                    "set": battle.get("set", definition.get("set", "")),
                    "field_map": definition.get("field_map", ""),
                    "stage": battle.get("map", definition.get("stage", "")),
                    "outcome": battle.get("outcome") or record.get("outcome", ""),
                    "message_index": index + 1,
                    "unique_text_count": len(valid_texts),
                    "message_events": battle.get("messages", ""),
                    "text_bytes": length,
                    "text_preview_bytes": len(preview_bytes),
                    "text_preview_hex": preview_bytes.hex(),
                    "text_preview_base64": base64.b64encode(preview_bytes).decode("ascii"),
                    "text_truncated": text_truncated,
                    "texts_truncated": battle.get("texts_truncated", ""),
                    "text_events_dropped": battle.get("text_events_dropped", ""),
                    "report_storage_complete": storage_complete,
                    "text": value,
                })
                written += 1
    return written
