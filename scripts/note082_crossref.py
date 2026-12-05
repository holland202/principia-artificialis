"""Print the registered Crossref title candidates for note082 Amendment 3 as JSON."""
import json
import sys
from urllib.request import Request, urlopen

DOIS = ("10.1038/nature14539", "10.1038/nature16961", "10.1038/nature24270")
USER_AGENT = "PrincipiaArtificialis-CrossrefShelf/1.0 (+https://github.com/holland202/principia-artificialis)"


def candidates(doi):
    url = "https://api.crossref.org/works/" + doi
    with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=30) as response:
        record = json.load(response)["message"]
    titles = record["title"]
    if (record["DOI"].lower() != doi or not isinstance(titles, list) or len(titles) != 1
            or not isinstance(titles[0], str) or not titles[0].strip()):
        raise ValueError(f"Unexpected DOI or title metadata for {doi}")
    for suffix in ("", " [false control]"):
        title = titles[0] + suffix
        yield {
            "kind": "reference", "title": title,
            "claim": f"Crossref lists ‘{title}’ as a title for DOI {doi}.",
            "source": {"ref": doi, "url": url},
            "source_label": "Crossref bibliographic metadata",
            "check": {"type": "api_field", "url": url, "format": "json",
                      "field": "message.title", "equals": title},
        }


if __name__ == "__main__":
    rows = [candidate for doi in DOIS for candidate in candidates(doi)]
    json.dump(rows, sys.stdout, indent=2, ensure_ascii=False)
    print()
