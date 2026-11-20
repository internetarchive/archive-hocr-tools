"""Leftover page numbers (folios) in hocr-to-epub.

A printed page has a number and usually a running title; OCR carries both into
the text, and the furniture pass drops them. A lone numeral is only safe to call
"the page's own number" when the scan data agrees: the same characters are a
roman numeral, a chapter number, a contents entry, or the tail of a misread word.
These tests cover the decision, not the happy path.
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
    """A generator with just what the furniture pass reads."""
    gen = tool.EpubGenerator.__new__(tool.EpubGenerator)
    gen.page_numbers = {0: '9', 1: '10', 2: '11', 3: '12', 4: '13'}
    return gen


def head(page, text='PRIDE AND PREJUDICE.', fontsize=6):
    return {'page': page, 'raw': text, 'fontsize': fontsize,
            'norm': structure.normalize_head_text(text), 'numeral': None}


def folio(page, numeral, fontsize=6):
    return {'page': page, 'raw': numeral, 'fontsize': fontsize, 'norm': '',
            'numeral': numeral.lower()}


def line(text, top=10, size=6):
    return {'bbox': (0, top, 100, top + 8),
            'words': [{'text': text, 'fontsize': size}]}


def test_the_pages_own_number_goes_even_when_a_running_head_was_found(
        generator):
    """The folio list used to be reset by the running-head pass on its way out,
    so every page in a book with a running title kept its number as a
    paragraph."""
    occurrences = [head(p) for p in range(5)]
    occurrences += [folio(p, generator.page_numbers[p]) for p in range(5)]

    drop = generator._decide_furniture(occurrences, body_size=10)

    assert all((p, '') in drop for p in range(5)), 'the numbers'
    assert all((p, 'pride and prejudice') in drop for p in range(5)), \
        'the running title, which was already working'

    # Numbers with nothing else recurring still go on their own.
    drop = generator._decide_furniture(
        [folio(p, generator.page_numbers[p]) for p in range(4)], body_size=10)
    assert drop == {(p, '') for p in range(4)}


def test_a_lone_number_is_only_dropped_when_it_is_this_pages_number(
        generator):
    """Four ways the same characters are not a folio, measured on the books."""
    decide = generator._decide_furniture

    # Not this page's number: 'm' is a misread letter, not folio 9.
    assert decide([folio(0, 'm'), folio(1, '48'), folio(2, 'mmm')],
                  body_size=10) == set()
    # Bigger than the text: a chapter opener, which is set as display type.
    assert decide([folio(0, '9', fontsize=46), folio(1, '10', fontsize=51)],
                  body_size=10) == set()
    # On a page shaped like a contents list, the numbers are the entries.
    assert decide([folio(0, '9'), folio(1, '10')], body_size=10,
                  list_pages={0, 1}) == set()
    # Without scan data there is no claim to make about any number.
    generator.page_numbers = {}
    assert decide([folio(0, '12')], body_size=10) == set()

    # What counts as "this page's number", including the OCR damage: a zero
    # read as the letter o, and a leading digit lost.
    assert structure.folio_matches_token('3o', '30')
    assert structure.folio_matches_token('53', '353')
    assert not structure.folio_matches_token('xii', '12')
    assert not structure.folio_matches_token('m', '')

    # And what makes a page look like a list rather than prose: entries that
    # end in a number, in the middle of the page, over most of its lines.
    assert structure.is_list_shaped(['Pride 97', 'Mrs. Bennet 120', '105',
                                     'Heading to Chapter X 61',
                                     'Index of entries 133', '38'])
    assert not structure.is_list_shaped(
        ['It is a truth universally acknowledged, that a single man in',
         'possession of a good fortune, must be in want of a wife.',
         'However little known the feelings or views of such a man may',
         'be on his first entering a neighbourhood, this truth is'])
    # A cookbook is full of numbers, but they open the line instead of closing
    # it, and a page with three lines is too short to judge at all.
    assert not structure.is_list_shaped(['2 cups flour', '1 teaspoon salt',
                                         '3 eggs', '1 cup milk',
                                         'Mix the dry ingredients, add the '
                                         'eggs and beat smooth.'])
    assert not structure.is_list_shaped(['22', '24', '26'])


def test_only_this_pages_number_in_a_band_at_the_page_edge_is_furniture(
        tool, generator):
    """Where a line sits decides whether it may even be looked at: the middle of
    the page is the text block, whatever it says."""
    generator.furniture_drop = generator._decide_furniture(
        [folio(0, '9')], body_size=10)

    assert generator._is_furniture_line(0, line('9'), page_height=1000)
    assert generator._is_furniture_line(0, line('9', top=950),
                                        page_height=1000), \
        'plates that print their number below the text'
    assert not generator._is_furniture_line(0, line('9', top=500),
                                            page_height=1000)
    # An ornament line normalizes to the same empty key as a folio, so it used
    # to be taken along with one.
    assert not generator._is_furniture_line(0, line('***'), page_height=1000)
    # Bands of a 1000-high page: head to 120, foot from 880.
    band = generator._in_furniture_band
    assert band(0, 1000) and band(120, 1000)
    assert not band(121, 1000) and not band(879, 1000)
    assert band(880, 1000) and band(999, 1000)
    # A page without usable dimensions cannot be banded, so everything is a
    # candidate and the recurrence rules decide on their own.
    assert band(500, 0)

    # In the foot band, only a line that is nothing but a number -- or a number
    # with a running foot around it -- qualifies. Repeated fine print does not.
    candidate = tool.EpubGenerator._foot_band_candidate
    assert candidate('53', '53', '53')
    assert candidate('24 THE BOOK OF LOVE', None, '24')
    assert not candidate('24 THE BOOK OF LOVE', None, '88')
    assert not candidate('*If using self-rising flour, omit the salt', None,
                         '112')
