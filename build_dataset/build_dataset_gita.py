import json
from pathlib import Path

parent_dir = Path.cwd().parent

INPUT_DIR = parent_dir / "data/standardized/gita_gutenberg"
INPUT_NESTED = INPUT_DIR / "bhagavad_gita_nested.json"

OUT_DIR = parent_dir / "data/curated/gita_gutenberg"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_WRAPPED = OUT_DIR / "bhagavad_gita_nested_wrapped.json"
OUT_JSONL = OUT_DIR / "bhagavad_gita_stanzas_nested.jsonl"

def validate_chapters(chapters: list[dict]) -> None:
    errors = []

    # Basic checks
    if not isinstance(chapters, list) or not chapters:
        raise ValueError("chapters must be a non-empty list")

    # Chapter checks + stanza checks
    stanza_ids = set()
    for ch in chapters:
        ch_num = ch.get("chapter_num")
        if not isinstance(ch_num, int):
            errors.append(f"chapter_num missing/not int: {ch_num!r}")
            continue

        stanzas = ch.get("stanzas")
        if not isinstance(stanzas, list) or not stanzas:
            errors.append(f"chapter {ch_num} has no stanzas list")
            continue

        last_stanza_num = 0
        for st in stanzas:
            s_num = st.get("stanza_num")
            if not isinstance(s_num, int):
                errors.append(f"chapter {ch_num} has stanza_num missing/not int: {s_num!r}")
                continue

            # monotonic increasing per chapter
            if s_num <= last_stanza_num:
                errors.append(f"chapter {ch_num} stanza_num not increasing: {last_stanza_num} -> {s_num}")
            last_stanza_num = s_num

            # non-empty text
            text = st.get("stanza")  # your current key
            if not isinstance(text, str) or not text.strip():
                errors.append(f"chapter {ch_num} stanza {s_num} has empty/non-string text")

            # speaker type (allow None)
            speaker = st.get("speaker")
            if speaker is not None and not isinstance(speaker, str):
                errors.append(f"chapter {ch_num} stanza {s_num} speaker not str/None: {type(speaker)}")

            # stanza_id uniqueness (computed)
            sid = f"{ch_num:02d}-{s_num:03d}"
            if sid in stanza_ids:
                errors.append(f"duplicate stanza_id: {sid}")
            stanza_ids.add(sid)

    if errors:
        raise ValueError("VALIDATION FAILED:\n- " + "\n- ".join(errors))


def main():
    # load standardized data
    with open(INPUT_NESTED, "r", encoding="utf-8") as f:
        chapters = json.load(f)

    validate_chapters(chapters)

    # wrap the json
    wrapped_output = {
        "schema_version": "1.0.0",
        "source": {
            "project": "Project Gutenberg",
            "gutenberg_id": 2388,
            "translation": "Arnold",
            "format": "html"
        },
        "stats": {
            "chapter_count": len(chapters),
            "stanza_count": sum(len(ch["stanzas"]) for ch in chapters)
        },
        "chapters": chapters
    }

    with open(OUT_WRAPPED, "w", encoding="utf-8") as f:
        json.dump(wrapped_output, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Wrote wrapped nested JSON to {OUT_WRAPPED}")


    # JSONL for Spark
    rows_written = 0
    with open(OUT_JSONL, "w", encoding="utf-8") as f:
        for ch in chapters:
            ch_num = ch['chapter_num']
            for st in ch['stanzas']:
                row = {
                        "chapter_num": ch_num,
                        "chapter_title": ch.get("title"),
                        "text_num": st["stanza_num"],
                        "speaker": st.get("speaker"),
                        "text": st["stanza"],
                        "text_id": f"{ch_num:02d}-{st['stanza_num']:03d}",
                }
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                rows_written += 1

    print(f"Wrote {rows_written} rows to {OUT_JSONL}")


    data = json.load(open(OUT_WRAPPED, "r", encoding="utf-8"))
    print(type(data), len(data["chapters"]))





if __name__ == "__main__":
    main()




    '''
    print("Total chapters:", len(data))

    total_stanzas = 0
    for ch in data:
        total_stanzas += len(ch["stanzas"])

    print("Total stanzas:", total_stanzas)

    # Check first stanza as a sample
    print("\nSample stanza:")
    print(data[0]["stanzas"][0].get("stanza"))
    '''