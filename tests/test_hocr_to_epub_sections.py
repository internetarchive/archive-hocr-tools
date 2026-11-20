"""Where a book is cut into files, and where it must not be.

The deriver makes one XHTML file per section and the reader's chapter list out
of the same headings. Four mistakes made the books the testers reported: a
chapter that is not recognised leaves its pages in the previous file, which is
"one 655 KB file with two entries in the contents"; a running head or a recurring
subhead invents a chapter every time it appears; a file too large for the reading
system stops the book opening at all; and a book with nothing recognised in it
gets a contents list of one and no way in.
"""
import importlib.machinery
import importlib.util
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


@pytest.fixture
def generator(tool):
    return tool.EpubGenerator.__new__(tool.EpubGenerator)


def h1(text, page, fontsize=100.0):
    return {'kind': 'heading', 'level': 1, 'page': page, 'top_y': 100,
            'text': text, 'fontsize': fontsize}


def para(text, page):
    return {'kind': 'para', 'page': page, 'top_y': 200, 'text': text}


def marker(page):
    return {'kind': 'marker', 'page': page, 'top_y': 0,
            'html': '<pb %d></pb>' % page}


def page(page_idx, *items):
    headings = [item['text'] for item in items
                if item['kind'] == 'heading' and item['level'] == 1]
    return {'page': page_idx, 'items': list(items), 'headings': headings,
            'has_words': True, 'has_images': False}


def unwritten_book(pages=70):
    """A book with no heading the deriver understands: one long preamble."""
    return [page(i, para('text of printed page %d' % i, i), marker(i))
            for i in range(pages)]


def test_what_opens_a_chapter(generator):
    kind = generator._section_kind

    assert kind('3', fontsize=110.0, body_size=52.0) == 'chapter'
    # At text size the same numeral is a folio or a list entry, and with no
    # known body size the claim cannot be made at all.
    assert kind('3', fontsize=52.0, body_size=52.0) is None
    assert kind('3', fontsize=110.0, body_size=0.0) is None
    # A year set large, and one roman letter -- a dropped initial, a table
    # column, a folio misread as a letter -- open nothing.
    assert kind('1984', fontsize=110.0, body_size=52.0) is None
    assert kind('L', fontsize=110.0, body_size=52.0) is None
    # The ordinary vocabulary still works, and a display line that is none of
    # these belongs to the section it sits in.
    assert kind('CHAPTER VII', 40.0, 52.0) == 'chapter'
    assert kind('CONTENTS', 110.0, 52.0) == 'front'
    assert kind('SOMETHING ELSE', 110.0, 52.0) is None

    # Reading the number itself: "7." with the printed full stop is chapter
    # seven, "iiii" was never written by anyone, and a number nobody would use
    # as a chapter number is something else.
    assert structure.is_bare_number('7.') and structure.is_bare_number('XII')
    assert not structure.is_bare_number('1984')
    assert not structure.is_bare_number('Chapter 12')
    assert not structure.is_bare_number('iiii')
    assert structure.roman_value('xiv') == 14
    assert structure.roman_value('mxmi') is None
    # A chapter opened with nothing but its number still belongs in the
    # contents: that is where a reader looks for chapter six.
    assert structure.is_toc_entry('6') and structure.is_toc_entry('XII')
    assert not structure.is_toc_entry('L')


def test_a_recurring_heading_and_a_contents_page_start_nothing(generator):
    group = generator._group_sections

    # A book with a "Chapter Summary" box at the end of every chapter: the boxes
    # are subheads, and each one becoming a chapter and a contents entry is how
    # a book ends up with 40 chapters called "Chapter Summary".
    pages = [page(p, h1('Chapter Summary', p),
                  para('what came before, page %d' % p, p))
             for p in range(1, 5)]
    sections = group(pages, body_size=52.0)
    assert len(sections) == 1
    assert sections[0]['headings'] == []
    assert sum(1 for item in sections[0]['items']
               if item['kind'] == 'heading') == 4

    # A preface to the first edition and one to the second are two sections:
    # only a pattern of recurrence says "this is not a title".
    sections = group([page(1, h1('PREFACE', 1), para('a', 1)),
                      page(2, h1('PREFACE', 2), para('b', 2))], body_size=52.0)
    assert [s['kind'] for s in sections] == ['front', 'front']

    # A contents page that lists chapters as headings belongs to itself.
    sections = group([page(1, h1('CONTENTS', 1), h1('CHAPTER I', 1),
                            h1('CHAPTER II', 1), para('1  42', 1))],
                     body_size=52.0)
    assert [s['title'] for s in sections] == ['CONTENTS']

    # And a modern contents page that lists "1 / 2 / 3" is recognised by the
    # shape of the page, not by the word CONTENTS, which many books do not print
    # legibly -- or at all.
    generator.list_pages = {1}
    sections = group([page(1, h1('1', 1), h1('2', 1), h1('3', 1),
                            para('1  7', 1))], body_size=52.0)
    assert len(sections) == 1
    assert sections[0]['kind'] == 'preamble'


def test_an_oversized_section_is_cut_and_its_parts_are_reachable(generator):
    items = [para('x' * 200, 1) for _ in range(20)]

    parts = generator._split_items(items, limit=1200)
    assert len(parts) > 1
    assert [item for part in parts for item in part] == items
    assert all(len(generator._render_items(part)) <= 1200 for part in parts)

    # A cut never closes a file on a pagebreak marker, which would put "page
    # 12" at the bottom of the previous page, and never leaves a heading alone
    # at the end of a file looking like an empty chapter.
    mixed = []
    for page_idx in range(1, 12):
        mixed.append(para('x' * 200, page_idx))
        mixed.append(marker(page_idx + 1))
        mixed.append(h1('HEADING %d' % page_idx, page_idx))
    parts = generator._split_items(mixed, limit=1200)
    assert len(parts) > 1
    assert all(part[-1]['kind'] == 'para' for part in parts[:-1])

    # A block bigger than the ceiling cannot be cut; the walk has to get past it
    # rather than stop there.
    huge = para('y' * 5000, 1)
    parts = generator._split_items([huge, para('after it', 2)], limit=1000)
    assert parts[0] == [huge]
    assert len(parts) == 2

    # The parts after the first continue the section's name and state their own
    # contents entry, having no heading of their own to read one from.
    sections = [{'kind': 'chapter', 'title': 'INDEX',
                 'file': 'chapter_1.html', 'headings': ['INDEX'],
                 'items': items}]
    out = generator._cap_section_sizes(sections, limit=1200)
    assert out[0]['file'] == 'chapter_1.html'
    assert out[1]['file'] == 'chapter_1_part_2.html'
    assert out[1]['title'] == 'Index (continued)'
    assert out[1]['toc_title'] == 'Index (continued)'
    assert out[1]['headings'] == []
    assert [item for part in out for item in part['items']] == items

    # A section inside the ceiling is left alone, and file names stay unique as
    # the kinds alternate.
    small = [{'kind': 'chapter', 'title': 'CHAPTER I',
              'file': 'chapter_1.html', 'headings': ['CHAPTER I'],
              'items': [para('short', 1)]}]
    assert generator._cap_section_sizes(small, limit=1200) == small
    sections = generator._group_sections(
        [page(1, para('unheading start', 1)), page(2, h1('PREFACE', 2), para('p', 2)),
         page(3, h1('CHAPTER I', 3), para('c', 3)), page(4, h1('PREFACE', 4), para('p2', 4))],
        body_size=52.0)
    files = [s['file'] for s in sections]
    assert files == ['preamble.html', 'front_1.html', 'chapter_1.html',
                     'front_2.html']


def test_a_book_without_chapter_openings_is_cut_at_the_printed_pages(
        generator):
    """Not the author's structure, but what the alternative leaves the reader:
    one file, one contents entry, no start of the story."""
    pages = unwritten_book()

    sections = generator._group_sections(pages, body_size=52.0)

    assert set(section['kind'] for section in sections) == {'chapter'}
    assert [section['title'] for section in sections] == [
        'Pages 1\u201320', 'Pages 21\u201340', 'Pages 41\u201360',
        'Pages 61\u201370']
    assert all(section['toc_title'] for section in sections)
    assert sum(len(s['items']) for s in sections) == \
        sum(len(p['items']) for p in pages)

    # The labels use the numbers the book prints, when it prints both ends.
    # Without one end, the label stays in the leaf sequence: mixing the two
    # tells the reader that twenty pages are five.
    generator.page_numbers = {0: '112', 19: '131', 20: '132', 39: '151'}
    sections = generator._group_sections(unwritten_book(), body_size=52.0)
    assert sections[0]['title'] == 'Pages 112\u2013131'
    assert sections[1]['title'] == 'Pages 132\u2013151'
    generator.page_numbers = {20: '6'}
    assert generator._group_sections(unwritten_book(), body_size=52.0)[0][
        'title'] == 'Pages 1\u201320'

    # A book whose chapters were recognised is not cut up, and neither is a
    # short one: 30 pages needs no jump points.
    sections = generator._group_sections(
        [page(0, h1('CHAPTER I', 0), para('a', 0))] + unwritten_book(70)[1:],
        body_size=52.0)
    assert [s['kind'] for s in sections] == ['chapter']
    assert [s['title'] for s in sections] == ['CHAPTER I']
    assert [s['kind'] for s in generator._group_sections(unwritten_book(30),
                                                         body_size=52.0)] == \
        ['preamble']


def test_each_landmark_appears_once(generator):
    """A landmark says where the foreword *is*. Cutting the file it lives in
    into four pieces for size does not make four forewords."""
    generator.toc_entries = [('front_2.html', 'Foreword'),
                             ('front_2_part_2.html', 'Foreword (continued)'),
                             ('front_2_part_3.html', 'Foreword (continued)'),
                             ('chapter_1.html', '1'),
                             ('chapter_2.html', '2')]

    guide = generator._landmarks(
        {'front_2.html': 'front', 'front_2_part_2.html': 'front',
         'front_2_part_3.html': 'front', 'chapter_1.html': 'chapter',
         'chapter_2.html': 'chapter'}, cover_set=True)

    assert [entry['type'] for entry in guide] == [
        'cover', 'foreword', 'bodymatter']
    assert [entry['href'] for entry in guide] == [
        'cover.xhtml', 'front_2.html', 'chapter_1.html']

    # The contents page is the toc landmark, and is not listed twice.
    generator.toc_entries = [('front_1.html', 'Contents'),
                             ('chapter_1.html', 'CHAPTER I')]
    guide = generator._landmarks({'front_1.html': 'front',
                                  'chapter_1.html': 'chapter'},
                                 contents_href='front_1.html')
    assert [entry['type'] for entry in guide] == ['toc', 'bodymatter']
