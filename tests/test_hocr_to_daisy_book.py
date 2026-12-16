"""The DAISY build: furniture, page turns and the menu.

Three things the report found in the served DAISY files: running heads were
read aloud, a paragraph ended at every page turn, and the contents menu held
no chapters. These tests run a tiny scan through the deriver and look at the
DTBook it produces.
"""
import importlib.machinery
import importlib.util
import re
import zipfile
from os.path import dirname, join


def load_tool():
    here = dirname(__file__)
    loader = importlib.machinery.SourceFileLoader(
        'hocr_to_book', join(here, '..', 'bin', 'hocr-to-book'))
    spec = importlib.util.spec_from_loader('hocr_to_book', loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def words(text, top, size, y=0, conf=90):
    out = []
    x = 100
    for word in text.split():
        width = 20 * len(word)
        out.append(
            '<span class="ocrx_word" title="bbox %d %d %d %d; '
            'x_wconf %d; x_fsize %s">%s</span>'
            % (x, top, x + width, top + size, conf, size, word))
        x += width + 10
    return ''.join(out)


def page(lines, height=2000):
    """lines: [(text, top, fontsize)]; a page is 1000 x height."""
    pars = []
    for text, top, size in lines:
        pars.append(
            '<div class="ocr_par" title="bbox 100 %d 900 %d">'
            '<span class="ocr_line" title="bbox 100 %d 900 %d">%s</span>'
            '</div>'
            % (top, top + size, top, top + size, words(text, top, size)))
    return ('<div class="ocr_page" title=\'image "p" bbox 0 0 1000 %d\'>%s</div>'
            % (height, ''.join(pars)))


def document(pages):
    return '<html><body>%s</body></html>' % ''.join(pages)


def build(tmp_path, pages, scandata=None):
    tool = load_tool()
    hocr_path = tmp_path / 'book_hocr.html'
    hocr_path.write_text(document(pages))
    kwargs = dict(hocr_xml_file_path=str(hocr_path),
                  outfile=str(tmp_path / 'book.zip'))
    if scandata is not None:
        sd_path = tmp_path / 'book_scandata.xml'
        sd_path.write_text(scandata)
        kwargs['scandata_xml_file_path'] = str(sd_path)
    tool.DaisyGenerator(**kwargs)
    z = zipfile.ZipFile(str(tmp_path / 'book.zip'))
    xml = next(z.read(n).decode('utf8')
               for n in z.namelist() if n.endswith('_daisy.xml'))
    ncx = next(z.read(n).decode('utf8')
               for n in z.namelist() if n.endswith('_daisy.ncx'))
    return xml, ncx


def test_running_head_is_dropped_but_a_caps_paragraph_stays(tmp_path):
    """The old check only looked at one-line first/last paragraphs and matched
    a folio regex, so a running title set as its own line was read aloud on
    every page."""
    body_line = 'The quick brown fox jumps over the lazy dog today'
    pages = []
    for i in range(4):
        lines = [('a page heading repeated', 20, 15),
                 (body_line, 500, 30)]
        if i == 1:
            lines.append(('AN IMPORTANT NOTE IN CAPS', 900, 30))
        pages.append(page(lines))

    xml, _ncx = build(tmp_path, pages)

    assert 'heading repeated' not in xml
    assert 'AN IMPORTANT NOTE IN CAPS' in xml
    assert xml.count('quick brown fox') == 4
