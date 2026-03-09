import requests
from bs4 import BeautifulSoup
from pathlib import Path


def main():
    # URL of the Gutenberg text
    URL = "https://www.gutenberg.org/files/2388/2388-h/2388-h.htm"
    parent_dir = Path.cwd().parent

    output_dir = parent_dir / "data/raw/gita_gutenberg"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "bhagavad_gita_raw.html"

    # Fetch the page
    response = requests.get(URL)
    response.raise_for_status()

    # Save raw HTML
    output_file.write_text(response.text, encoding="utf-8")

    print(f"Raw HTML saved to {output_file}")

    # Parse HTML
    soup = BeautifulSoup(response.text, "html.parser")
    #soup.prettify()  # prints well-formatted HTML

    # Extract visible text
    raw_text = soup.get_text(separator="\n")

    text_file = output_dir / "bhagavad_gita_raw.txt"
    text_file.write_text(raw_text, encoding="utf-8")

    print(f"Raw extracted text saved to {text_file}")
    #print(f"Title: {soup.title.text}")





if __name__ == "__main__":
    main()



##testing

#first_paragraph = soup.find('p', class_="noindent")
#first_paragraph = soup.find('h3', class_="noindent")
#print(f"First paragraph text: {first_paragraph.text}")
'''
target_a = soup.find('a', id='chap01')
if target_a:
    target_h3 = target_a.parent
    print(target_h3.get_text(strip=True))
    #print(target_a.find_next(''))
'''

