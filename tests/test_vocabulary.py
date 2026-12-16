import unittest

from scripts.vocabulary import annotate_story_vocabulary


class VocabularyAnnotationTests(unittest.TestCase):
    def test_marks_exact_article_occurrence(self):
        source = (
            "A blood flow problem can affect the brain.\n\n"
            "#### TERM CARD\n\n"
            "**Blood flow**\n\nThe movement of blood.\n"
            "#### Questions\n\n1. What is blood flow?\n"
        )
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertIn('<mark class="key-term" data-vocab-term="Blood flow">blood flow</mark>', marked)
        self.assertEqual(audit[0]["status"], "matched")
        self.assertEqual(audit[0]["occurrences"], 1)

    def test_missing_term_is_reported_and_not_marked_in_quiz(self):
        source = (
            "The article explains the weather.\n\n"
            "#### TERM CARD\n\n**Drought**\n\nA long dry period.\n"
            "#### Questions\n\n1. What is a drought?\n"
        )
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertNotIn("<mark", marked)
        self.assertEqual(audit[0]["status"], "missing")

    def test_repeated_term_is_reported_as_ambiguous(self):
        source = (
            "Blood flow changes. Blood flow matters.\n\n"
            "#### TERM CARD\n\n**Blood flow**\n\nThe movement of blood.\n"
        )
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertEqual(marked.count('<mark class="key-term"'), 1)
        self.assertEqual(audit[0]["status"], "ambiguous")
        self.assertEqual(audit[0]["occurrences"], 2)

    def test_source_and_term_card_are_never_highlighted(self):
        source = (
            "The article is about health.\n\n"
            "#### Source\n\nBlood flow report.\n\n"
            "#### TERM CARD\n\n**Blood flow**\n\nThe movement of blood.\n"
        )
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertNotIn("<mark", marked)
        self.assertEqual(audit[0]["status"], "missing")


if __name__ == "__main__":
    unittest.main()
