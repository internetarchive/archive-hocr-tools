"""Illustrations in hocr-to-epub.

A plate is cropped out of the scan and put into the page it came from. Two
things go wrong if it is treated as just another block in the reading order: it
is announced as a picture with no name, and it interrupts a sentence that
continues on the next page, so the reader gets half a clause, a picture, and then
the rest of the clause.
"""
import importlib.machinery
import importlib.util
from os.path import dirname, join

import pytest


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


def para(text, page):
    return {'kind': 'para', 'page': page, 'top_y': 0, 'text': text}


def marker(page):
    return {'kind': 'marker', 'page': page, 'top_y': 0,
            'html': '<pb %d></pb>' % page}


def image(src, page):
    return {'kind': 'image', 'page': page, 'top_y': 0, 'src': src}


def heading(text, page):
    return {'kind': 'heading', 'page': page, 'top_y': 0, 'level': 1,
            'text': text}


def test_a_plate_is_a_figure_and_not_announced(generator):
    """With no caption and no description, "image" is all a screen reader would
    say, so it says nothing instead."""
    assert generator._render_items([image('image_0012_00.jpeg', 12)]) == (
        '<figure><img src="image_0012_00.jpeg" alt="" role="presentation"/>'
        '</figure>')

    html = generator._render_items([para('Her father had been an', 12),
                                    image('i.jpeg', 12),
                                    para('attorney in Meryton', 12)])
    assert '<p>Her father had been an</p>' in html
    assert '<figure>' in html
    assert '<p>attorney in Meryton</p>' in html


def test_a_plate_goes_after_the_sentence_it_sits_in(generator):
    join = generator._join_paragraphs

    # One sentence across a page turn with the plate in the way: the paragraph
    # stays whole and the plate follows it.
    out = join([para('Her father had been an', 12), image('plate.jpeg', 12),
                marker(13), para('attorney in Meryton.', 13)])
    assert [item['kind'] for item in out] == ['para', 'image']
    assert out[0]['text'] == ('Her father had been an <pb 13></pb>'
                              'attorney in Meryton.')

    # Two plates in the same break both follow, in the order they were set.
    out = join([para('the two halves of one', 12), image('a.jpeg', 12),
                marker(13), image('b.jpeg', 13), para('sentence.', 13)])
    assert out[0]['text'] == 'the two halves of one <pb 13></pb>sentence.'
    assert [item['src'] for item in out[1:]] == ['a.jpeg', 'b.jpeg']

    # A plate between the marker and the text: the marker belongs inside the
    # joined paragraph, not behind the plate.
    out = join([para('an', 12), marker(13), image('plate.jpeg', 13),
                para('attorney in Meryton.', 13)])
    assert out[0]['text'].index('<pb 13>') < \
        out[0]['text'].index('attorney in Meryton')
    assert [item['kind'] for item in out] == ['para', 'image']

    # Where the paragraphs do not join at all, nothing moves.
    out = join([para('Her father had been an attorney.', 12),
                image('plate.jpeg', 12), marker(13),
                para('Mr. Bennet was quite disconcerted.', 13)])
    assert [item['kind'] for item in out] == ['para', 'image', 'marker', 'para']

    # A heading still interrupts the sentence, plate or no plate.
    out = join([para('Her father had been an', 12), image('plate.jpeg', 12),
                heading('CHAPTER XIII', 13), para('attorney in Meryton.', 13)])
    assert [item['kind'] for item in out] == ['para', 'image', 'heading',
                                              'para']
