import unittest

from scripts.vocabulary import annotate_story_vocabulary


class VocabularyAnnotationTests(unittest.TestCase):
    def test_marks_exact_article_occurrence(self):
        source = """A blood flow problem.

#### TERM CARD

**Blood flow**

The movement of blood.
#### Questions

1. What is blood flow?
"""
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertIn('<mark class="key-term" data-vocab-term="Blood flow">blood flow</mark>', marked)
        self.assertEqual(audit[0]["status"], "matched")
        self.assertEqual(audit[0]["occurrences"], 1)

    def test_missing_term_is_not_matched_in_quiz(self):
        source = """The article explains the weather.

#### TERM CARD

**Drought**

A long dry period.
#### Questions

1. What is a drought?
"""
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertNotIn("<mark", marked)
        self.assertEqual(audit[0]["status"], "missing")

    def test_repeated_term_is_reported_as_ambiguous(self):
        source = """Blood flow changes. Blood flow matters.

#### TERM CARD

**Blood flow**

The movement of blood.
"""
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertEqual(marked.count('<mark class="key-term"'), 1)
        self.assertEqual(audit[0]["status"], "ambiguous")
        self.assertEqual(audit[0]["occurrences"], 2)

    def test_source_and_term_card_are_never_highlighted(self):
        source = """The article is about health.

#### Source

Blood flow report.

#### TERM CARD

**Blood flow**

The movement of blood.
"""
        marked, audit = annotate_story_vocabulary(source, "sample")
        self.assertNotIn("<mark", marked)
        self.assertEqual(audit[0]["status"], "missing")


if __name__ == "__main__":
    unittest.main()
