import unittest

from scripts.vocabulary import annotate_explicit_vocabulary


class ExplicitVocabularyTests(unittest.TestCase):
    def test_marks_only_the_explicitly_annotated_source_span(self):
        source = """The [[vocab:orbit|orbital path]] is useful. Another orbit appears here.

#### TERM CARD

**Orbital path** <!-- vocab:orbit -->

The path followed by an object.
"""
        rendered, entries = annotate_explicit_vocabulary(source, "sample")
        self.assertIn('<mark class="key-term" data-vocab-id="orbit">orbital path</mark>', rendered)
        self.assertIn("Another orbit appears here.", rendered)
        self.assertEqual(entries, [{"id": "orbit", "text": "orbital path"}])

    def test_rejects_card_without_body_marker(self):
        source = """A sentence.

#### TERM CARD

**Orbit** <!-- vocab:orbit -->

A path in space.
"""
        with self.assertRaisesRegex(ValueError, "missing explicit vocabulary markers"):
            annotate_explicit_vocabulary(source, "sample")

    def test_rejects_marker_without_card(self):
        source = "The [[vocab:orbit|orbit]] is useful."
        with self.assertRaisesRegex(ValueError, "missing TERM CARD section"):
            annotate_explicit_vocabulary(source, "sample")

    def test_rejects_duplicate_markers(self):
        source = """The [[vocab:orbit|orbit]] is useful. Another [[vocab:orbit|orbit]] appears.

#### TERM CARD

**Orbit** <!-- vocab:orbit -->

A path in space.
"""
        with self.assertRaisesRegex(ValueError, "exactly one body span"):
            annotate_explicit_vocabulary(source, "sample")

    def test_rejects_duplicate_card_ids(self):
        source = """The [[vocab:orbit|orbit]] is useful.

#### TERM CARD

**Orbit** <!-- vocab:orbit -->

A path.

**Orbital path** <!-- vocab:orbit -->

A path.
"""
        with self.assertRaisesRegex(ValueError, "duplicate vocabulary card ID"):
            annotate_explicit_vocabulary(source, "sample")

    def test_rejects_untagged_card_in_opted_in_article(self):
        source = """The [[vocab:orbit|orbit]] is useful.

#### TERM CARD

**Orbit** <!-- vocab:orbit -->

A path.

**Planet**

A world.
"""
        with self.assertRaisesRegex(ValueError, "every TERM CARD heading"):
            annotate_explicit_vocabulary(source, "sample")

    def test_rejects_legacy_article_without_explicit_markers(self):
        source = """The article discusses orbit.

#### TERM CARD

**Orbit**

A path in space.
"""
        with self.assertRaisesRegex(ValueError, "missing explicit vocabulary markers"):
            annotate_explicit_vocabulary(source, "legacy")



    def test_allows_untouched_legacy_archive_when_explicitly_enabled(self):
        source = """The article discusses orbit.

#### TERM CARD

**Orbit**

A path in space.
"""
        rendered, entries = annotate_explicit_vocabulary(source, "legacy", allow_legacy=True)
        self.assertEqual(rendered, source)
        self.assertEqual(entries, [])

    def test_does_not_allow_partially_migrated_legacy_article(self):
        source = """The [[vocab:orbit|orbit]] is useful.

#### TERM CARD

**Orbit**

A path in space.
"""
        with self.assertRaisesRegex(ValueError, "every TERM CARD heading"):
            annotate_explicit_vocabulary(source, "legacy", allow_legacy=True)

    def test_rejects_card_text_that_does_not_match_marked_text(self):
        source = """The [[vocab:orbit|orbital path]] is useful.

#### TERM CARD

**Orbit** <!-- vocab:orbit -->

A path in space.
"""
        with self.assertRaisesRegex(ValueError, "does not match marked text"):
            annotate_explicit_vocabulary(source, "sample")

if __name__ == "__main__":
    unittest.main()
