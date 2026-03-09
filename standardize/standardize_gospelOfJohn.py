import re
from pathlib import Path

import requests
import pandas as pd
from bs4 import BeautifulSoup

import json

def main():
    parent_dir = Path.cwd().parent

    RAW_HTML = parent_dir / "data/raw/gospelOfJohn_ECW/gospelOfJohn_raw.html"
    OUT_DIR = parent_dir / "data/standardized/gospelOfJohn_ECW"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON = OUT_DIR / "gospelOfJohn_nested.json"

    chapter_titles = ["The Word Made Flesh, Witness of John the Baptist, First Disciples",
        "Water into Wine, Clearing the Temple",
        "Jesus Teaches Nicodemus, John's Testimony",
        "Samaritan Woman, Healing the Official's Son",
        "Healing at Bethesda Pool, Witness of the Father",
        "Feeding 5,000, Walking on Water, Bread of Life",
        "Jesus at the Feast of Tabernacles",
        "The Adulterous Woman, Claims of Jesus",
        "Healing a Man Born Blind, Spiritual Blindness",
        "The Good Shepherd",
        "The Raising of Lazarus",
        "Anointing at Bethany, Triumphal Entry",
        "Washing Disciples' Feet, Prediction of Betrayal",
        "The Way to the Father, Promise of the Holy Spirit",
        "The Vine and the Branches, World Hates Disciples",
        "Work of the Holy Spirit, Sorrow to Joy",
        "The High Priestly Prayer",
        "Betrayal, Arrest, Trials",
        "Crucifixion, Death, Burial",
        "Resurrection, Appearance to Disciples",
        "Epilogue, Recommissioning Disciples" 
        ]


    # open soup object
    with open(RAW_HTML, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, 'html.parser')

    # parse verses
    CHAPTER_SIGN = "John."
    VERSE_SIGN = "] "
    chapters = []

    for h3_tag in soup.find_all('h3'):
        text = h3_tag.text.strip()
        if text.startswith(CHAPTER_SIGN):
            _, _, num = text.partition('.')
            chapter_text = []

            # iterate through everything after this h3
            for sibling in h3_tag.next_siblings:

                if sibling.name == 'h3':
                    break

                if sibling:
                    if sibling.get_text(" ", strip=True).isdigit():
                        verse_num = sibling.get_text(" ", strip=True)
                    if sibling.get_text(" ", strip=True).startswith(VERSE_SIGN): 
                        verse_text = sibling.get_text(" ", strip=True)[2:].replace('\n', '')
                        chapter_text.append({
                            "verse_num": int(verse_num),
                            "verse_text": verse_text
                        })

                    else:
                        pass

            chapters.append({
                "chapter_num": int(num),
                "title": chapter_titles[int(num)-1],
                #"text": full_text,
                "verses": chapter_text # []
            })



    #chapters = []
    '''
    for chapter in chapters:
        print(chapter['verses'][17]) #print(chapter["title"]) #print(chapter['verses'][17])
    '''

    json_path = OUT_DIR / "gospelOfJohn_nested.json"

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
    for verse in chapters[1]['verses']:
        if "Jesus" in verse['verse_text']: 
            print(verse["verse_text"])
            print()
    '''


    #test = p_element.text #.get_text()
    #test = re.sub(r'\s+', ' ', test).strip()
    #print("\033[31mHE LIVES\033[0m")
    '''
    if p_element:
        print(f"Found element text: \n{test}")
        # To access other attributes, use bracket notation:
        # print(p_element['id'])
    else:
        print("Element not found")
    '''


