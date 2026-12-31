"""CSV export of battle messages actually displayed during an X1 battle sweep."""

import csv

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
    "text",
)


def write_battle_texts_csv(path, records, battles):
    """Write unique runtime-displayed texts, retaining the battle that showed each one.

    \`records\` is expected in the sweep's deterministic battle order. The game report
    already deduplicates the strings within one battle and caps them at 24 entries
    (240-byte storage slots). Repeated text in different battles is intentionally
    kept because its provenance differs.
    """
    definitions = {battle["id"]: battle for battle in battles if isinstance(battle, dict) and battle.get("id")}
    written = 0
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=BATTLE_TEXT_FIELDS)
        writer.writeheader()
        for record in records:
            if not isinstance(record, dict):
                continue
            report = record.get("report")
            if not isinstance(report, dict):
                continue
            battle = report.get("battle")
            if not isinstance(battle, dict):
                continue
            battle_id = battle.get("id") or record.get("id", "")
            definition = definitions.get(battle_id, {})
            texts = battle.get("texts")
            if not isinstance(texts, list):
                continue
            valid_texts = [value for value in texts if isinstance(value, str)]
            for index, value in enumerate(texts, 1):
                if not isinstance(value, str):
                    continue
                writer.writerow({
                    "battle_id": battle_id,
                    "think": battle.get("think", definition.get("think", "")),
                    "set": battle.get("set", definition.get("set", "")),
                    "field_map": definition.get("field_map", ""),
                    "stage": battle.get("map", definition.get("stage", "")),
                    "outcome": battle.get("outcome") or record.get("outcome", ""),
                    "message_index": index,
                    "unique_text_count": len(valid_texts),
                    "message_events": battle.get("messages", ""),
                    "text": value,
                })
                written += 1
    return written
