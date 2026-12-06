import unittest

from scripts.equation_references import (
    equation_id, link_equation_references, local_note_links, protect_notion_math,
)


class EquationReferencesTest(unittest.TestCase):
    def test_preserves_nested_inline_math_and_display_tags(self):
        equations = []

        def stash(display, tex):
            equations.append((display, tex))
            return f"MATH{len(equations)}"

        source = r"A $p(x)_{\text{Contribution of $x_1$}}$ and $$u_t(x)\tag{1}$$."
        self.assertEqual(protect_notion_math(source, stash), "A MATH1 and MATH2.")
        self.assertEqual(equations, [
            (False, r"p(x)_{\text{Contribution of $x_1$}}"),
            (True, r"u_t(x)\tag{1}"),
        ])

    def test_rejects_unclosed_math_instead_of_losing_content(self):
        with self.assertRaisesRegex(ValueError, "Unclosed math"):
            protect_notion_math("A $x", lambda display, tex: tex)

    def test_only_reviewed_references_in_prose_become_buttons(self):
        source = ('<p>Use (1), (i), and (99); equation 13 in Song et al. &amp; '
                  '<a href="paper.pdf">(1)</a><code>(1)</code><pre>(i)</pre>'
                  '<button>(1)</button><em>then (1)</em>.</p>')
        rendered = link_equation_references(source, ["1", "i"])
        self.assertEqual(rendered.count('class="equation-ref"'), 3)
        self.assertEqual(rendered.count('data-equation-ref="' + equation_id("1") + '"'), 2)
        for untouched in ['(99)', 'equation 13 in Song et al. &amp;',
                          '<a href="paper.pdf">(1)</a>', '<code>(1)</code>',
                          '<pre>(i)</pre>', '<button>(1)</button>']:
            self.assertIn(untouched, rendered)
        self.assertNotIn('href="#equation-', rendered)

    def test_notion_links_use_local_notes_without_rewriting_other_destinations(self):
        page_id = "3df0ad69a5f881439a72fceeea290aef"
        entries = [{"sourceId": page_id, "category": "Paper Reviews", "slug": "ddpm"}]
        urls = [
            "/p/" + page_id + "?source=copy_link",
            "https://app.notion.com/p/DDPM-" + page_id,
            "https://www.notion.so/3df0ad69-a5f8-8143-9a72-fceeea290aef",
            "https://example.notion.site/DDPM-" + page_id,
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(local_note_links('<a href="' + url + '">DDPM</a>', entries, "notes"),
                                 '<a href="ddpm.html">DDPM</a>')
        self.assertEqual(local_note_links('<a href="' + urls[0] + '">DDPM</a>', entries, "experiences"),
                         '<a href="../notes/ddpm.html">DDPM</a>')
        for url in ["https://arxiv.org/abs/2210.02747", "ddpm.html",
                    "https://example.com/" + page_id,
                    "https://app.notion.com/p/" + "a" * 32]:
            source = '<a href="' + url + '">link</a>'
            self.assertEqual(local_note_links(source, entries, "notes"), source)

    def test_titles_and_toggle_labels_stay_plain(self):
        source = ('<h2>Equation (1)</h2><details><summary><strong>Derive (1)</strong>'
                  '</summary><p>Apply (1).</p></details><h3>Result (1)</h3>')
        rendered = link_equation_references(source, ["1"])
        self.assertEqual(rendered.count('class="equation-ref"'), 1)
        self.assertIn('<h2>Equation (1)</h2>', rendered)
        self.assertIn('<summary><strong>Derive (1)</strong></summary>', rendered)
        self.assertIn('<h3>Result (1)</h3>', rendered)


if __name__ == "__main__":
    unittest.main()
