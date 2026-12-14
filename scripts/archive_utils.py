import json

def merge_archive(output, fresh, excluded=()):
    excluded = {str(x) for x in excluded}

    if not fresh:
        raise RuntimeError(
            "No usable new data. Keeping existing archive."
        )

    old = []

    if output.exists():
        old = json.loads(
            output.read_text(encoding="utf-8")
        )

        if not isinstance(old, list):
            raise RuntimeError("Invalid existing archive.")

    merged = {}
    old_ids = {str(x["id"]) for x in old}

    for item in fresh:
        vid = str(item["id"])
        if vid not in excluded:
            merged[vid] = item

    new_count = len(set(merged) - old_ids)
    retained = 0

    for item in old:
        vid = str(item["id"])

        if vid not in merged and vid not in excluded:
            merged[vid] = item
            retained += 1

    print("Previous archive:", len(old))
    print("Fetched items:", len(fresh))
    print("New items:", new_count)
    print("Retained old items:", retained)
    print("Merged archive:", len(merged))

    return list(merged.values())


def save_archive(output, items):
    temp = output.with_suffix(".json.tmp")

    temp.write_text(
        json.dumps(
            items,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    temp.replace(output)
