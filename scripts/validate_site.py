import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.assets = []
        self.labels = set()
        self.fields = []
        self.lang = None
        self.title_count = 0
        self.main_ids = []
        self.current_pages = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "html":
            self.lang = attributes.get("lang")
        if tag == "title":
            self.title_count += 1
        element_id = attributes.get("id")
        if element_id:
            self.ids.append(element_id)
        if tag == "main":
            self.main_ids.append(element_id)
        if tag == "a" and attributes.get("href"):
            self.links.append(attributes["href"])
        if tag == "link" and attributes.get("href"):
            self.assets.append(attributes["href"])
        if tag in {"script", "img", "source"} and attributes.get("src"):
            self.assets.append(attributes["src"])
        if tag == "label" and attributes.get("for"):
            self.labels.add(attributes["for"])
        if tag == "input" and attributes.get("type", "text") != "hidden":
            self.fields.append(attributes)
        if attributes.get("aria-current") == "page":
            self.current_pages += 1


def parse_page(path):
    parser = PageParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser


def local_path(reference, current_page):
    parts = urlsplit(reference)
    if parts.scheme or parts.netloc:
        return None, parts
    relative_path = unquote(parts.path).lstrip("/") or current_page
    target = (ROOT / relative_path).resolve()
    try:
        target.relative_to(ROOT)
    except ValueError:
        return None, parts
    return target, parts


def main():
    errors = []
    pages = sorted(ROOT.glob("*.html"))
    if not pages:
        errors.append("Geen HTML-pagina's gevonden.")

    parsers = {}
    for page in pages:
        name = page.relative_to(ROOT).as_posix()
        parser = parse_page(page)
        parsers[name] = parser
        if parser.lang != "nl":
            errors.append(f"{name}: html lang moet 'nl' zijn.")
        if parser.title_count != 1:
            errors.append(f"{name}: precies één title-element vereist.")
        if parser.main_ids != ["main-content"]:
            errors.append(f"{name}: main#main-content ontbreekt.")
        if parser.current_pages != 1:
            errors.append(f"{name}: precies één actieve navigatielink vereist.")
        if "main-content" not in parser.ids or "#main-content" not in parser.links:
            errors.append(f"{name}: skip link naar hoofdinhoud ontbreekt.")
        duplicates = sorted(key for key, count in Counter(parser.ids).items() if count > 1)
        for duplicate in duplicates:
            errors.append(f"{name}: dubbel id '{duplicate}'.")
        for field in parser.fields:
            field_id = field.get("id")
            if not field_id:
                errors.append(f"{name}: inputveld zonder id.")
            elif field_id not in parser.labels:
                errors.append(f"{name}: label ontbreekt voor '{field_id}'.")

    for name, parser in list(parsers.items()):
        for reference in parser.links:
            target, parts = local_path(reference, name)
            if target is None:
                continue
            if not target.is_file():
                errors.append(f"{name}: gelinkte pagina ontbreekt: {reference}")
                continue
            if parts.fragment and target.suffix == ".html":
                target_name = target.relative_to(ROOT).as_posix()
                target_parser = parsers.get(target_name) or parse_page(target)
                if unquote(parts.fragment) not in target_parser.ids:
                    errors.append(f"{name}: anker ontbreekt: {reference}")
        for reference in parser.assets:
            target, _ = local_path(reference, name)
            if target is not None and not target.is_file():
                errors.append(f"{name}: asset ontbreekt: {reference}")

    if errors:
        print("Validatie mislukt:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Gevalideerd: {len(pages)} HTML-pagina’s, interne links, ankers, assets en formuliervelden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
