import re
from pathlib import Path

import requests
import pandas as pd
from bs4 import BeautifulSoup

import json


def insert_space(match):
  # group 1 is the lowercase, group 2 is the uppercase
  return match.group(1) + ' ' + match.group(2)

def roman_to_int(s):
    values = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    total = 0
    prev = 0
    for ch in reversed(s):
        val = values[ch]
        total += val if val >= prev else -val
        prev = val
    return total

def int_to_roman(num: int) -> str:
    values = [
        (1000, "M"),
        (900,  "CM"),
        (500,  "D"),
        (400,  "CD"),
        (100,  "C"),
        (90,   "XC"),
        (50,   "L"),
        (40,   "XL"),
        (10,   "X"),
        (9,    "IX"),
        (5,    "V"),
        (4,    "IV"),
        (1,    "I"),
    ]

    roman = []
    for value, symbol in values:
        while num >= value:
            roman.append(symbol)
            num -= value
    return "".join(roman)

def extract_speaker_and_text(stanza_text: str):
    """
    If stanza starts with 'Speaker:' on the first line, return (speaker, text_without_speaker).
    Otherwise return (None, original_text).
    """
    lines = stanza_text.splitlines()
    if not lines:
        return None, stanza_text

    first = lines[0].strip()

    # Only treat it as a speaker label if the colon is on the first line
    if ":" in first:
        speaker, rest_first = first.split(":", 1)
        speaker = speaker.strip()

        # Heuristic: speaker names are short (avoid misclassifying long sentences with colons)
        if 1 <= len(speaker) <= 30 and speaker.replace(" ", "").isalpha():
            remaining_lines = []
            if rest_first.strip():
                remaining_lines.append(rest_first.strip())
            remaining_lines.extend([ln.strip() for ln in lines[1:] if ln.strip()])

            text = "\n".join(remaining_lines).strip()
            #text = text.replace("%\'","'")
            return speaker, text
    elif "." in first:
        speaker, rest_first = first.split(".", 1)
        speaker = speaker.strip()

        # Heuristic: speaker names are short (avoid misclassifying long sentences with colons)
        if 1 <= len(speaker) <= 30 and speaker.replace(" ", "").isalpha():
            remaining_lines = []
            if rest_first.strip():
                remaining_lines.append(rest_first.strip())
            remaining_lines.extend([ln.strip() for ln in lines[1:] if ln.strip()])

            text = "\n".join(remaining_lines).strip()
            #text = text.replace("%\'","'")
            return speaker, text
    return None, stanza_text

def main():
    parent_dir = Path.cwd().parent

    RAW_HTML = parent_dir / "data/raw/gita_gutenberg/bhagavad_gita_raw.html"
    OUT_DIR = parent_dir / "data/standardized/gita_gutenberg"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TEXT = OUT_DIR / "bhagavad_gita_transcribed.txt"
    OUT_JSON = OUT_DIR / "bhagavad_gita_nested.json"

    # open soup object
    with open(RAW_HTML, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, 'html.parser')

    # parse chapters, stanzas, lines, speakers
    chapters = []
    target_a = soup.find(class_="t3b")
    contents = target_a.find_next(class_="t3b").find_next().find_next()

    #stops at next paragraph after contents section
    ch_num = 0
    while contents.name != 'p':
        ch_num += 1
        chapter = {
            "chapter_num": ch_num, 
            "href": contents.get('href').replace('#', ""), 
            "roman": int_to_roman(ch_num), 
            "title": contents.get_text(strip=True),
            "stanzas": []
            }
        ## MIGHT NEED TO REMOVE THE # SIGN FROM HREF FOR LATER USE
        chapters.append(chapter)

        contents = contents.find_next().find_next()



    ch_break = "-------------------------------------"
    with open(OUT_TEXT, "w") as output:
        for i in range(len(chapters)):
            output.write(f"{ch_break}\nCHAPTER {i+1} - {chapters[i]['title']}\n{ch_break}\n")
            start_id = chapters[i]['href']
            end_id = chapters[i+1]['href'] if i+1 < len(chapters) else None

            start_anchor = soup.find("a", id=start_id)
            poem = start_anchor.find_next(class_="poem")


            end_anchor = soup.find("a", id=end_id) if end_id else None
            
            node = start_anchor
            stanza_num = 0
            current_speaker = None
            while True:
                node = node.find_next()
                if node is None:
                    break
                if end_anchor is not None and node == end_anchor:
                    break

                if getattr(node, "get", None) and node.get("class") and "poem" in node.get("class"):
                    stanza = node
                    txt = stanza.get_text(strip=True)
                    if txt and "HERE END" not in txt:
                        full_stanza = re.sub(r'([a-z])([A-Z])', insert_space, stanza.get_text(separator="\n", strip=True)).replace("[FN#4]","")
                        stanza_num += 1
                        speaker, clean_text = extract_speaker_and_text(full_stanza)
                        if speaker:
                            current_speaker = speaker
                        else:
                            speaker = current_speaker  # carry forward (may still be None)

                        chapters[i]['stanzas'].append({
                            "stanza_num": stanza_num,
                            "speaker": speaker,      # None if not present
                            "stanza": clean_text     # stanza text without "Speaker:" line
                        })
                        output.write(full_stanza + "\n\n")



    #first = chapters[3]["stanzas"][3]
    #print("Speaker:", first["speaker"])

    #for s in chapters[2]["stanzas"][:10]:
    #    print(s["stanza_num"], s["speaker"])
    #print(chapters[2]['stanzas'][2].get('stanza'))

    json_path = OUT_DIR / "bhagavad_gita_nested.json"

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(
            chapters,
            f,
            ensure_ascii=False,   # keep proper Unicode
            indent=2              # human-readable
        )

    print(f"Exported {len(chapters)} chapters to {json_path}")



if __name__ == "__main__":
    main()

    '''
    with open(OUT_DIR, "w") as output:
        for i, chapter in enumerate(chapters):
            target_a = soup.find('a', id=chapters[i]['href'])
            if target_a:
                target = target_a.parent
                output.write(f"{target.get_text(strip=True)}\n")
                verse = target.find_next()
                target = target.find_next(class_="poem")
                while target.find_next(class_="poem"):
                    verse = target
                    if verse.get_text(strip=True) and "HERE ENDETH" not in verse.get_text(strip=True):
                        full_verse = re.sub(r'([a-z])([A-Z])', insert_space, verse.get_text(separator="\n", strip=True))
                        output.write(full_verse + "\n\n")
                    target = target.find_next()
                #print(full_verse + "\n\n")
    '''