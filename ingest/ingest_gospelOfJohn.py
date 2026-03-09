import requests
from bs4 import BeautifulSoup
from pathlib import Path

def main():
    URL = "https://www.earlychristianwritings.com/text/john-kjv.html"
    parent_dir = Path.cwd().parent
    output_dir = parent_dir / "data/raw/gospelOfJohn_ECW"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "gospelOfJohn_raw.html"

    # Fetch the page
    response = requests.get(URL)
    response.raise_for_status()

    # Save raw HTML
    output_file.write_text(response.text, encoding="utf-8")
    print(f"Raw HTML saved to {output_file}")

    # Parse HTML
    soup = BeautifulSoup(response.text, "html.parser")

    # Extract visible text
    raw_text = soup.get_text(separator="\n")

    text_file = output_dir / "gospelOfJohn_raw.txt"
    text_file.write_text(raw_text, encoding="utf-8")

    print(f"Raw extracted text saved to {text_file}")





if __name__ == "__main__":
    main()