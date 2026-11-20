"""What the catalogue says about this build, and the labels the reader sees.

The summary and its ``schema:`` properties are the only thing a reader sees
before choosing the file, so they have to describe *this* build: one recommended
hazard value, no ``accessibilityControl`` claims (those belong to the reading
app), and an explicit statement when the print edition's illustrations were left
out. The file titles, contents entries and landmark labels are shown and spoken
by reading systems, so they are title-cased -- and the book's own name belongs in
the OPF and the NCX docTitle, not in the navigation document.
"""
import importlib.machinery
import importlib.util
import tempfile
from os.path import dirname, join

import pytest

import hocr.structure as structure


def load_tool():
    here = dirname(__file__)
    loader = importlib.machinery.SourceFileLoader(
        'hocr_to_epub', join(here, '..', 'bin', 'hocr-to-epub'))
    spec = importlib.util.spec_from_loader('hocr_to_epub', loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


@pytest.fixture(scope='module')
def tool():
    return load_tool()


def build_metadata(tool, has_text=True, has_images=False,
                   print_illustrations=False, toc_entries=(),
                   page_numbers=None, low_confidence=()):
    generator = tool.EpubGenerator.__new__(tool.EpubGenerator)
    generator.has_text = has_text
    generator.has_images = has_images
    generator.print_illustrations = print_illustrations
    generator.toc_entries = list(toc_entries)
    generator.page_numbers = page_numbers or {}
    generator.low_confidence_pages = list(low_confidence)
    generator.skipped_low_confidence_pages = []
    generator.book = tool.epub.EpubBook()
    generator.book.reset()
    generator.set_accessibility_metadata()
    return generator.book


def schema(book, prop):
    """Values of one ``schema:`` property as the book carries them."""
    values = []
    for elements in book.metadata.values():
        for element, entries in elements.items():
            if element != 'meta':
                continue
            for text, attr in entries:
                if (attr or {}).get('property') == prop:
                    values.append(text)
    return values


def summary(book):
    return ' '.join(schema(book, 'schema:accessibilitySummary'))


def test_the_claims_describe_this_build(tool):
    book = build_metadata(tool)

    # One hazard value, the recommended one; the three "no...Hazard" values it
    # replaces display the same and are not what the vocabulary asks for.
    assert schema(book, 'schema:accessibilityHazard') == ['none']
    assert 'noFlashingHazard' not in str(book.metadata)
    # The W3C vocabulary does not apply accessibilityControl to a resource that
    # is not integrated with its user interface: keyboard, touch and voice
    # control are the reading app's business, not the file's.
    assert schema(book, 'schema:accessibilityControl') == []
    # Pages too poor to read are mentioned rather than passed off as text.
    assert 'poor ocr quality' in \
        summary(build_metadata(tool, low_confidence=[(4, 40.0)])).lower()


def test_illustrations_are_announced_when_they_were_left_out(tool):
    """The sentence keys on the picture boxes the scan recorded, so a text-only
    book never claims to have dropped something it never had."""
    assert ('Illustrations from the print edition are not included.'
            in summary(build_metadata(tool, print_illustrations=True)))
    assert 'not included' not in \
        summary(build_metadata(tool, print_illustrations=False))
    # With the plates in, what is missing is their description instead.
    text = summary(build_metadata(tool, has_images=True,
                                  print_illustrations=True))
    assert 'missing meaningful alternative text' in text
    assert 'are not included' not in text


def test_modes_and_features_follow_the_content(tool):
    for has_text, has_images, modes in ((True, False, ['textual']),
                                        (True, True, ['textual', 'visual']),
                                        (False, True, ['visual'])):
        book = build_metadata(tool, has_text=has_text, has_images=has_images)
        assert schema(book, 'schema:accessMode') == modes
        assert schema(book, 'schema:accessModeSufficient') == modes

    # Guards the feature-derivation work against these edits.
    features = schema(build_metadata(
        tool, toc_entries=[('chapter_1.html', 'CHAPTER I')],
        page_numbers={20: '6'}), 'schema:accessibilityFeature')
    for feature in ('displayTransformability', 'tableOfContents',
                    'structuralNavigation', 'pageBreakMarkers',
                    'pageNavigation'):
        assert feature in features
    # Nothing emitted, nothing claimed.
    assert schema(build_metadata(tool, has_text=False),
                  'schema:accessibilityFeature') == ['none']


def test_labels_are_title_cased(tool):
    assert structure.label_case('CHAPTER VII') == 'Chapter VII'
    assert structure.label_case('THE BOOK OF DANIEL') == 'The Book of Daniel'
    assert structure.label_case('LIST OF ILLUSTRATIONS') == \
        'List of Illustrations'
    assert structure.label_case('NON-VERBAL TESTS') == 'Non-Verbal Tests'
    assert structure.label_case('CHAPTER THE LAST') == 'Chapter the Last'
    # The book's own capitalisation survives, so a proper noun is never
    # lowercased; and a word that merely looks like a roman numeral is cased.
    assert structure.label_case('Alice in Wonderland') == 'Alice in Wonderland'
    assert structure.label_case('CHAPTER XXVIII') == 'Chapter XXVIII'
    assert structure.label_case('THE CIVIL WAR') == 'The Civil War'
    # Labels pass through several surfaces, so applying the helper twice must
    # not change the result.
    for text in ('CHAPTER VII', 'CONTENTS', 'A TALE OF TWO CITIES'):
        assert structure.label_case(structure.label_case(text)) == \
            structure.label_case(text)


def test_the_navigation_document_is_not_titled_with_the_book(tool):
    """ebooklib fills the nav <title> and the contents <h2> with the book
    title, which reads as a chapter called Pride and Prejudice."""
    import ebooklib.epub as epub
    book = epub.EpubBook()
    book.reset()
    book.language = 'en'
    book.set_title('Pride and prejudice')
    book.toc = [epub.Link('chapter_1.html', 'Chapter I', 'toc_0')]
    book.guide = [{'type': 'toc', 'title': 'Contents', 'href': 'f.html'}]
    nav = epub.EpubNav()
    book.add_item(nav)
    writer = tool.LangEpubWriter(
        join(tempfile.gettempdir(), 'nav_title_test.epub'), book, {})

    tree_str = writer._get_nav(nav)
    assert b'<title>Table of Contents</title>' in tree_str
    assert b'<h2>Table of Contents</h2>' in tree_str
    assert b'Pride and prejudice' not in tree_str
    assert b'<h2>Guide</h2>' in tree_str     # the other navs keep their heading
