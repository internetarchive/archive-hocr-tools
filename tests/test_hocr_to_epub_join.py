"""Paragraphs that a page turn split in half (hocr-to-epub).

OCR gives one block per run of lines, so a sentence that runs across a page
turn arrives as two halves with a pagebreak marker between them, and the joining
pass puts them back together. Both shipped bugs: the marker was flushed in
front of the first half, so a reader asking for page 11 was taken to page 10's
text; and a leftover folio between the halves merged "53" into the next
sentence.
"""
import importlib.machinery
import importlib.util
import random
import re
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


@pytest.fixture(scope='module')
def joiner(tool):
    """A generator with just what the joining pass reads."""
    return tool.EpubGenerator.__new__(tool.EpubGenerator)


def para(text, page):
    return {'kind': 'para', 'page': page, 'top_y': 0, 'text': text}


def marker(page):
    return {'kind': 'marker', 'page': page, 'top_y': 0,
            'html': '<pb %d></pb>' % page}


def hr(page):
    return {'kind': 'hr', 'page': page, 'top_y': 0}


def heading(text, page, level=1):
    return {'kind': 'heading', 'page': page, 'top_y': 0, 'level': level,
            'text': text}


def kinds(items):
    return [(item['kind'], item.get('text', item.get('html')))
            for item in items]


def marker_pages(items):
    """Pages of the markers in an item list, inline ones included.

    A marker that was merged into a paragraph lives inside its text, so both
    forms have to be counted to see whether any page break went missing.
    """
    pages = []
    for item in items:
        if item['kind'] == 'marker':
            pages.append(item['page'])
        elif item['kind'] == 'para':
            pages.extend(int(num) for num
                         in re.findall(r'<pb (\d+)></pb>', item['text']))
    return pages


def test_a_page_turn_in_the_middle_of_a_sentence_is_closed_up(joiner):
    out = joiner._join_paragraphs([
        para('Her father had been an', 10),
        marker(11),
        para('attorney in Meryton', 11),
    ])
    assert [item['kind'] for item in out] == ['para']
    assert out[0]['text'] == \
        'Her father had been an <pb 11></pb>attorney in Meryton'

    # A hyphenated word is rebuilt, with the break left inside it: the word
    # really is split over the two pages.
    out = joiner._join_paragraphs([para('the art\x7f', 10), marker(11),
                                   para('ists painted it', 11)])
    assert re.sub(r'<pb \d+></pb>', '', out[0]['text']) == \
        'the artists painted it'

    # A placeholder with nothing after it: the word was complete, so the
    # placeholder goes away rather than being printed.
    out = joiner._join_paragraphs([para('until before\x7f', 10), marker(11),
                                   para('THE END', 11)])
    assert [item['kind'] for item in out] == ['para', 'marker', 'para']
    assert out[0]['text'] == 'until before'
    assert '\x7f' not in str(kinds(out))


def test_a_refused_join_leaves_the_marker_with_its_own_page(joiner):
    """The round 5 regression.

    A proper noun after the page turn means the halves stay separate (the
    lowercase rule is deliberately conservative). The marker used to be flushed
    in front of the first half, so the reader who asked for page 11 was taken to
    page 10's text.
    """
    out = joiner._join_paragraphs([
        para('She walked to the', 10),
        marker(11),
        para('London bridge', 11),
    ])
    assert kinds(out) == [
        ('para', 'She walked to the'),
        ('marker', '<pb 11></pb>'),
        ('para', 'London bridge'),
    ]

    out = joiner._join_paragraphs([
        para('She walked home.', 10), marker(11), para('It was late', 11)])
    assert (out[1]['kind'], out[1]['page']) == ('marker', 11)

    # Whether two blocks are one sentence at all. A leftover folio is not the
    # end of a sentence, and merging it puts "53" inside the next one.
    continues = joiner._continues_sentence
    assert continues('Her father had been an', 'attorney in Meryton')
    assert not continues('Her father had been an', 'The attorney in Meryton')
    assert not continues('Her father had been an.', 'attorney in Meryton')
    assert not continues('53', 'attorney in Meryton')
    assert not continues('xvii', 'attorney in Meryton')
    assert not continues('', 'attorney')
    assert structure.is_folio_only('53')
    assert not structure.is_folio_only('Chapter 12')


def test_odd_shapes_lose_no_pagebreak_and_invert_none(joiner):
    """The shapes the fixtures produce that are not the simple case.

    Nothing may go missing -- the page list and the NCX are built from these --
    and a marker for page N may never be followed by text from before N.
    """
    cases = [
        ('markers at the end of a section',
         [para('the last line', 10), marker(11), marker(12)]),
        ('heading interrupts',
         [para('and the sentence would', 10), marker(11), heading('CHAPTER II', 11),
          para('have gone on', 11)]),
        ('stray folio between the halves',
         [para('Her father had been an', 10), para('53', 10), marker(11),
          para('attorney in Meryton', 11)]),
        ('join then refusal',
         [para('one half of a', 10), marker(11), para('sentence, more', 11),
          marker(12), para('New sentence', 12)]),
        ('markers with no text after them at all',
         [marker(11), marker(12)]),
    ]
    for name, items in cases:
        out = joiner._join_paragraphs(items)
        assert marker_pages(out) == marker_pages(items), name
        seen = None
        for item in out:
            if item['kind'] == 'marker':
                seen = item['page']
            elif seen is not None and item.get('page', 0) < seen:
                pytest.fail('page %s text follows the marker for page %s (%s)'
                            % (item['page'], seen, name))


def test_fuzz_invariants(joiner):
    """The same invariants over random streams (fixed seed: deterministic).

    Guards the loop arithmetic in _join_paragraphs: the index must always
    advance (no hang), no marker and no word may be lost, none may land in
    front of an earlier page's text, and plates may move to the end of the
    paragraph they sat in but may not be dropped or reordered.
    """
    def letters(items):
        """Alphabetic characters, ignoring the markers folded into the text."""
        return sum(len(re.findall(r'\w', re.sub(r'<pb \d+></pb>', '',
                                                item.get('text', ''))))
                   for item in items if 'text' in item)

    def sources(items):
        return [item['src'] for item in items if item['kind'] == 'image']

    rng = random.Random(20261116)
    for _ in range(2000):
        items = random_items(rng)
        out = joiner._join_paragraphs(items)          # hangs if i stalls
        assert marker_pages(out) == marker_pages(items), items
        assert letters(out) == letters(items), items
        assert sources(out) == sources(items), items
        # a placeholder at the end of a paragraph always resolves: either the
        # next paragraph continues the word, or the word is complete and the
        # placeholder is dropped
        assert '\x7f' not in ''.join(entry.get('text', '') for entry in out)
        seen = None
        for entry in out:
            if entry['kind'] == 'marker':
                seen = entry['page']
            elif seen is not None and entry.get('page', 0) < seen:
                pytest.fail('marker for page %s precedes page %s text in %r'
                            % (seen, entry.get('page'), items))


def random_items(rng):
    """A random item stream shaped like a real page run: paragraphs in page
    order, markers at the page boundaries, the occasional heading or rule."""
    items = []
    page = 1
    for _ in range(rng.randrange(1, 14)):
        roll = rng.random()
        if roll < 0.18:
            items.append(marker(page))
            page += rng.choice([1, 1, 1, 2])
        elif roll < 0.23:
            items.append({'kind': 'image', 'page': page, 'top_y': 0,
                          'src': 'p%03d.jpg' % len(items)})
        elif roll < 0.30:
            items.append(heading('CHAPTER %d' % page, page))
        elif roll < 0.34:
            items.append(hr(page))
        else:
            tail = rng.choice(['a sentence that ends', 'a clause that ran',
                               'the art\x7f', 'a complete stop.', '53',
                               'xvii', '42 items', ''])
            head = rng.choice(['and it went on', 'London bridge', 'ists',
                               'A new one', '37', ''])
            items.append(para(tail, page))
            if rng.random() < 0.5:
                items.append(marker(page + 1))
                page += 1
                items.append(para(head, page))
    return items
