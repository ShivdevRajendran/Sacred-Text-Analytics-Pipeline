import json
from pathlib import Path

parent_dir = Path.cwd().parent

INPUT_DIR = parent_dir / "data/standardized/gospelOfJohn_ECW"
INPUT_NESTED = INPUT_DIR / "gospelOfJohn_nested.json"

OUT_DIR = parent_dir / "data/curated/gospelOfJohn_ECW"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_WRAPPED = OUT_DIR / "gospelOfJohn_ECW.json"
OUT_JSONL = OUT_DIR / "gospelOfJohn_ECW.jsonl"

def validate_chapters(chapters: list[dict]) -> None:
    errors = []

    # Basic checks
    if not isinstance(chapters, list) or not chapters:
        raise ValueError("chapters must be a non-empty list")

    # Chapter checks + verse checks
    verse_ids = set()
    for ch in chapters:
        ch_num = ch.get("chapter_num")           #############
        if not isinstance(ch_num, int):
            errors.append(f"chapter_num missing/not int: {ch_num!r}")
            #print(ch)
            #print()
            continue

        verses = ch.get("verses")
        if not isinstance(verses, list) or not verses:
            errors.append(f"chapter {ch_num} has no verses list")
            continue

        last_verse_num = 0
        for v in verses:
            v_num = int(v.get("verse_num"))
            if not isinstance(v_num, int):
                errors.append(f"chapter {ch_num} has verse_num missing/not int: {v_num!r}")
                continue

            # monotonic increasing per chapter
            if v_num <= last_verse_num:
                errors.append(f"chapter {ch_num} verse_num not increasing: {last_verse_num} -> {v_num}")
            last_verse_num = v_num

            # non-empty text
            text = v.get("verse_text")  # your current key
            if not isinstance(text, str) or not text.strip():
                errors.append(f"chapter {ch_num} verse {v_num} has empty/non-string text")

            # speaker type (allow None)
            speaker = v.get("speaker")
            if speaker is not None and not isinstance(speaker, str):
                errors.append(f"chapter {ch_num} verse {v_num} speaker not str/None: {type(speaker)}")

            # verse_id uniqueness (computed)
            vid = f"{ch_num:02d}-{v_num:03d}"
            if vid in verse_ids:
                errors.append(f"duplicate verse_id: {vid}")
            verse_ids.add(vid)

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
            "verse_count": sum(len(ch["verses"]) for ch in chapters)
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
            for v in ch['verses']:
                row = {
                        "chapter_num": ch_num,
                        "chapter_title": ch.get("title"),
                        "text_num": v["verse_num"],
                        "speaker": v.get("speaker"),
                        "text": v["verse_text"],
                        "text_id": f"{ch_num:02d}-{v['verse_num']:02d}",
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