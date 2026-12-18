#!/usr/bin/env python3
"""Checks the static site in a directory, failing on any of these:

- a page without <!doctype html>, a lang on <html> or a non-empty <title>
- HTML that is not well-formed: an element never closed, an end tag that closes the wrong element,
  an end tag on a void element such as </img>, or a self-closing element outside SVG and MathML
- an attribute repeated on one element, an id repeated on one page, or an <img> without alt
- a <script>, a <style> or a style attribute
- an internal link or asset that resolves to no file inside the directory, served as Workers
  static assets serve it (/privacy from privacy.html), or a #fragment naming no id on its page
- a src or other non-link URL that loads from another site, or a link to another site without https
- a stylesheet that imports or loads a url() from another site
- a served file with a TODO that names someone, as in TODO(name)
- no 404.html

Usage: check_site.py <public directory>
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}

URL_ATTRIBUTES = {"href", "src", "srcset", "action", "poster", "data"}


class Page(HTMLParser):
    """One page, parsed strictly: an end tag HTML lets an author leave out is still required."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.errors: list[str] = []
        self.open: list[tuple[str, int]] = []
        self.ids: set[str] = set()
        self.urls: list[tuple[str, str, int]] = []
        self.lang: str | None = None
        self.title = ""
        self.in_title = False
        self.has_doctype = False

    def handle_decl(self, decl: str) -> None:
        if decl.lower() == "doctype html":
            self.has_doctype = True

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._attributes(tag, attrs)
        if tag not in VOID_ELEMENTS:
            self.open.append((tag, self.getpos()[0]))
        if tag == "title":
            self.in_title = True

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._attributes(tag, attrs)
        # Inside SVG and MathML, any element may close itself.
        foreign = any(name in ("svg", "math") for name, _ in self.open)
        if tag not in VOID_ELEMENTS and not foreign:
            self.errors.append(f"line {self.getpos()[0]}: <{tag}/> is not a void element")

    def handle_endtag(self, tag: str) -> None:
        line = self.getpos()[0]
        if tag in VOID_ELEMENTS:
            self.errors.append(f"line {line}: </{tag}> closes a void element")
            return
        if not self.open:
            self.errors.append(f"line {line}: </{tag}> closes nothing")
            return
        expected, opened = self.open.pop()
        if expected != tag:
            self.errors.append(f"line {line}: </{tag}> closes <{expected}> from line {opened}")
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data

    def _attributes(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line = self.getpos()[0]
        names = [name for name, _ in attrs]
        for name in set(names):
            if names.count(name) > 1:
                self.errors.append(f"line {line}: <{tag}> repeats {name}")
        values = dict(attrs)
        if tag == "html":
            self.lang = values.get("lang")
        if tag == "img" and values.get("alt") is None:
            self.errors.append(f"line {line}: <img> has no alt")
        if tag == "script":
            self.errors.append(f"line {line}: <script> is not allowed")
        # The content security policy allows only the site's own stylesheet.
        if tag == "style" or "style" in values:
            self.errors.append(f"line {line}: inline style on <{tag}> is blocked by the content security policy")
        if element_id := values.get("id"):
            if element_id in self.ids:
                self.errors.append(f"line {line}: id {element_id} repeated")
            self.ids.add(element_id)
        for name, value in attrs:
            if name in URL_ATTRIBUTES and value is not None:
                for url in value.split(",") if name == "srcset" else [value]:
                    self.urls.append((name, url.strip().split(" ")[0], line))


def resolve(public: Path, page: Path, path: str) -> Path | None:
    """The file a site path is served from, as Workers static assets serve it, or None."""
    target = public / path.lstrip("/") if path.startswith("/") else page.parent / path
    candidates = [target] if target.suffix else [target.with_suffix(".html"), target / "index.html"]
    if path.endswith("/"):
        candidates = [target / "index.html"]
    for candidate in candidates:
        if candidate.is_file() and public.resolve() in candidate.resolve().parents:
            return candidate
    return None


def check_page(public: Path, page: Path, parsed: dict[Path, Page]) -> list[str]:
    content = parsed[page]
    errors = list(content.errors)
    if not content.has_doctype:
        errors.append("no <!doctype html>")
    if not content.lang:
        errors.append("<html> has no lang")
    if not content.title.strip():
        errors.append("no <title>")
    for tag, line in content.open:
        errors.append(f"line {line}: <{tag}> is never closed")

    for attribute, url, line in content.urls:
        parts = urlsplit(url)
        if parts.scheme in ("mailto", "tel"):
            continue
        if parts.scheme or parts.netloc:
            if attribute != "href":
                errors.append(f"line {line}: {attribute} loads {url} from another site")
            elif parts.scheme != "https":
                errors.append(f"line {line}: {url} is not https")
            continue
        target = page if not parts.path else resolve(public, page, parts.path)
        if target is None:
            errors.append(f"line {line}: {url} does not resolve")
            continue
        if parts.fragment and target.suffix == ".html" and parts.fragment not in parsed[target].ids:
            errors.append(f"line {line}: {url} names no id on {target.relative_to(public)}")
    return [f"{page.relative_to(public)}: {error}" for error in errors]


def check_todos(public: Path) -> list[str]:
    """Served files are public, so a TODO in them names no one: `TODO:`, never `TODO(name):`."""
    errors = []
    for served in sorted(path for path in public.rglob("*") if path.is_file()):
        if served.suffix not in (".html", ".css", ".txt", "") and served.name != "_headers":
            continue
        for number, line in enumerate(served.read_text(encoding="utf-8").splitlines(), start=1):
            if re.search(r"TODO\(", line):
                errors.append(f"{served.relative_to(public)}: line {number}: TODO names someone")
    return errors


def check_stylesheets(public: Path) -> list[str]:
    errors = []
    for stylesheet in sorted(public.rglob("*.css")):
        text = stylesheet.read_text(encoding="utf-8")
        if "@import" in text or re.search(r"url\(\s*['\"]?(https?:)?//", text):
            errors.append(f"{stylesheet.relative_to(public)}: loads from another site")
    return errors


def check_site(public: Path) -> list[str]:
    """Every fault found in the site in [public]; empty when it passes."""
    pages = sorted(public.rglob("*.html"))
    if not pages:
        return [f"no pages in {public}"]

    parsed = {}
    for page in pages:
        parser = Page()
        parser.feed(page.read_text(encoding="utf-8"))
        parser.close()
        parsed[page] = parser
    errors = [error for page in pages for error in check_page(public, page, parsed)]
    errors += check_stylesheets(public)
    errors += check_todos(public)
    if not (public / "404.html").is_file():
        errors.append("no 404.html")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    public = Path(sys.argv[1])
    errors = check_site(public)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print(f"{len(list(public.rglob('*.html')))} pages checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
