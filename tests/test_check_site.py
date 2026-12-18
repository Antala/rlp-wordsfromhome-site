import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from check_site import check_site  # noqa: E402


def page(body: str, *, lang: str = ' lang="en"', title: str = "A page", doctype: str = "<!doctype html>\n") -> str:
    return f"""{doctype}<html{lang}>
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
{body}
</body>
</html>
"""


class CheckSiteTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.public = Path(directory.name) / "public"
        self.write("index.html", page('<h1 id="top">Home</h1>\n<p><a href="/privacy#who">Privacy</a></p>'))
        self.write("privacy.html", page('<h2 id="who">Who</h2>\n<p><a href="/">Home</a></p>'))
        self.write("404.html", page("<h1>Not found</h1>"))
        self.write("style.css", "body { color: black; }\n")
        self.write("images/mark.svg", "<svg></svg>\n")

    def write(self, path: str, text: str) -> None:
        target = self.public / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def errors_with(self, body: str, **options: str) -> list[str]:
        self.write("index.html", page(body, **options))
        return check_site(self.public)

    def assertFault(self, errors: list[str], fragment: str) -> None:
        self.assertTrue(any(fragment in error for error in errors), f"no error mentions {fragment!r}: {errors}")

    def test_a_sound_site_passes(self) -> None:
        self.assertEqual(check_site(self.public), [])

    def test_clean_urls_resolve_to_html_files(self) -> None:
        self.assertEqual(self.errors_with('<a href="/privacy">Privacy</a>'), [])

    def test_an_unclosed_element_fails(self) -> None:
        self.assertFault(self.errors_with("<div><p>Text</p>"), "closes <div>")

    def test_a_mismatched_end_tag_fails(self) -> None:
        self.assertFault(self.errors_with("<p><em>Text</p></em>"), "</p> closes <em>")

    def test_a_self_closing_html_element_fails(self) -> None:
        self.assertFault(self.errors_with("<div/>"), "<div/> is not a void element")

    def test_self_closing_svg_elements_pass(self) -> None:
        self.assertEqual(self.errors_with('<svg viewBox="0 0 24 24"><path d="M0 0h1"/></svg>'), [])

    def test_a_page_without_a_doctype_fails(self) -> None:
        self.assertFault(self.errors_with("<p>Text</p>", doctype=""), "no <!doctype html>")

    def test_an_end_tag_on_a_void_element_fails(self) -> None:
        self.assertFault(self.errors_with('<img src="/images/mark.svg" alt=""></img>'), "</img> closes a void element")

    def test_a_link_outside_the_site_fails(self) -> None:
        (self.public.parent / "outside.html").write_text(page("<p>Outside</p>"), encoding="utf-8")
        self.assertFault(self.errors_with('<a href="../outside.html">Out</a>'), "../outside.html does not resolve")

    def test_a_page_without_lang_fails(self) -> None:
        self.assertFault(self.errors_with("<p>Text</p>", lang=""), "no lang")

    def test_a_page_without_a_title_fails(self) -> None:
        self.assertFault(self.errors_with("<p>Text</p>", title=""), "no <title>")

    def test_a_broken_link_fails(self) -> None:
        self.assertFault(self.errors_with('<a href="/nowhere">Gone</a>'), "/nowhere does not resolve")

    def test_a_missing_anchor_fails(self) -> None:
        self.assertFault(self.errors_with('<a href="/privacy#missing">Gone</a>'), "names no id")

    def test_a_missing_image_fails(self) -> None:
        self.assertFault(self.errors_with('<img src="/images/gone.png" alt="">'), "does not resolve")

    def test_an_image_without_alt_fails(self) -> None:
        self.assertFault(self.errors_with('<img src="/images/mark.svg">'), "has no alt")

    def test_a_repeated_id_fails(self) -> None:
        self.assertFault(self.errors_with('<p id="a">One</p><p id="a">Two</p>'), "id a repeated")

    def test_a_script_fails(self) -> None:
        self.assertFault(self.errors_with("<script></script>"), "<script> is not allowed")

    def test_an_inline_style_fails(self) -> None:
        self.assertFault(self.errors_with('<p style="color: red">Text</p>'), "inline style")

    def test_an_asset_from_another_site_fails(self) -> None:
        self.assertFault(self.errors_with('<img src="https://example.org/a.png" alt="">'), "from another site")

    def test_a_plain_http_link_fails(self) -> None:
        self.assertFault(self.errors_with('<a href="http://example.org/">Out</a>'), "is not https")

    def test_an_https_link_to_another_site_passes(self) -> None:
        self.assertEqual(self.errors_with('<a href="https://example.org/">Out</a>'), [])

    def test_a_stylesheet_loading_from_another_site_fails(self) -> None:
        self.write("style.css", "body { background: url(https://example.org/a.png); }\n")
        self.assertFault(check_site(self.public), "style.css: loads from another site")

    def test_a_todo_naming_someone_fails(self) -> None:
        self.assertFault(self.errors_with("<!-- TODO(someone): finish -->"), "TODO names someone")

    def test_a_plain_todo_passes(self) -> None:
        self.assertEqual(self.errors_with("<!-- TODO: finish -->"), [])

    def test_a_site_without_a_404_page_fails(self) -> None:
        (self.public / "404.html").unlink()
        self.assertFault(check_site(self.public), "no 404.html")


if __name__ == "__main__":
    unittest.main()
