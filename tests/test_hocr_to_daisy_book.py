"""The DAISY build: furniture, page turns and the menu.

Three things the report found in the served DAISY files: running heads were
read aloud, a paragraph ended at every page turn, and the contents menu held
no chapters. These tests run a tiny scan through the deriver and look at the
DTBook it produces.
"""
import importlib.machinery
import importlib.util
import re
import shutil
import subprocess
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


def scandata(pages):
    """scandata.xml with a pageNumber for each leaf; the first is a title page
    so the deriver starts reading there."""
    entries = ''
    for i, num in enumerate(pages):
        page_type = '<pageType>Title</pageType>' if i == 0 else ''
        entries += ('<page leafNum="%d"><pageNumber>%s</pageNumber>%s</page>'
                    % (i, num, page_type))
    return '<book><bookData/><pageData>%s</pageData></book>' % entries


def test_paragraph_crosses_a_page_turn_with_the_number_inside(tmp_path):
    """A paragraph must not end at every page turn: the sentence stays one
    <p>, the page number sits inside it, and the SMIL keeps one entry per
    paragraph plus one per page number, in document order."""
    pages = [
        page([('The sentence runs across the', 500, 30)]),
        page([('page turn and ends here.', 500, 30)]),
    ]
    xml, ncx = build(tmp_path, pages, scandata(['1', '2']))

    assert re.search(
        r'<p\b[^>]*>\s*The sentence runs across the\s*'
        r'<pagenum\b[^>]*>2</pagenum>\s*page turn and ends here\.\s*</p>', xml)
    para = re.search(
        r'<p\b[^>]*id="([^"]+)"[^>]*>\s*The sentence.*?'
        r'<pagenum\b[^>]*id="([^"]+)"', xml, re.S)
    p_id, pn_id = para.group(1), para.group(2)
    z = zipfile.ZipFile(str(tmp_path / 'book.zip'))
    smil = z.read(next(n for n in z.namelist()
                       if n.endswith('_daisy.smil'))).decode('utf8')
    p_par = smil.index('<par id="%s"' % p_id)
    pn_par = smil.index('id="%s"' % pn_id)
    assert p_par < pn_par
    assert len(re.findall(r'<par\b[^>]*id="%s"' % re.escape(p_id), smil)) == 1
    assert len(re.findall(r'<par\b[^>]*id="%s"' % re.escape(pn_id), smil)) == 1
    assert len(re.findall(r'<pageTarget\b', ncx)) == 2


def test_a_page_with_only_furniture_keeps_its_page_target(tmp_path):
    """Every printed page keeps a page target, even when nothing but the
    running head was on it: the number is written as its own element."""
    body_line = 'One two three four five six seven eight.'
    head = ('a page heading repeated', 20, 15)
    pages = [
        page([head, (body_line, 500, 30)]),
        page([head]),
        page([head, (body_line, 500, 30)]),
    ]
    xml, ncx = build(tmp_path, pages, scandata(['1', '2', '3']))

    assert sorted(re.findall(r'<pageTarget\b[^>]*value="([^"]+)"', ncx)) == \
        ['1', '2', '3']
    # Page 2's number is a standalone pagenum, not inside a paragraph.
    assert re.search(r'<pagenum\b[^>]*>2</pagenum>', xml)
    assert not re.search(
        r'<p\b[^>]*>(?:(?!</p>).)*?<pagenum\b[^>]*>2</pagenum>', xml, re.S)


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


def nav_labels(ncx):
    navmap = ncx.split('<navMap', 1)[-1].split('</navMap>', 1)[0]
    return [re.sub(r'\s+', ' ', t).strip()
            for t in re.findall(r'<navLabel>\s*<text>(.*?)</text>', navmap, re.S)]


def test_sections_are_flat_navpoints_and_front_matter_is_one_entry(tmp_path):
    """The menu used to have one 'Book' entry and no chapters. Detected
    sections become level1/h1 navpoints; unlabelled opening pages become one
    Front matter entry with display lines as bridgeheads, not menu entries."""
    body = 'The quick brown fox jumps over the lazy dog today.'
    pages = [
        page([('A BOOK TITLE', 200, 60), ('Copyright 2024 by the author.', 500, 30)]),
        page([('PREFACE', 200, 60), (body, 500, 30)]),
        page([('CHAPTER I', 200, 30), (body, 500, 30)]),
        page([('CHAPTER II', 200, 30), (body, 500, 30)]),
    ]
    xml, ncx = build(tmp_path, pages, scandata(['i', '1', '2', '3']))

    assert nav_labels(ncx)[-4:] == \
        ['Front matter', 'Preface', 'Chapter I', 'Chapter II']
    assert re.search(r'<bridgehead\b[^>]*>A BOOK TITLE</bridgehead>', xml)
    assert re.search(r'<p\b[^>]*>Copyright 2024 by the author\.</p>', xml)
    assert re.search(r'<h1\b[^>]*>PREFACE</h1>', xml)
    assert re.search(r'<h1\b[^>]*>CHAPTER I</h1>', xml)
    assert len(re.findall(r'<pageTarget\b', ncx)) == 4
    assert 'This book has chapter navigation.' in xml


def test_a_book_with_no_chapters_gets_page_range_entries(tmp_path):
    """Nothing recognised must not leave the menu with a lone Book entry:
    the EPUB page fallback is used, and the notice does not claim chapters."""
    body = 'One two three four five six seven eight nine ten.'
    pages = [page([(body, 500, 30)]) for _ in range(60)]
    xml, ncx = build(tmp_path, pages, scandata([str(i + 1) for i in range(60)]))

    assert nav_labels(ncx)[-3:] == \
        ['Pages 1\u201320', 'Pages 21\u201340', 'Pages 41\u201360']
    assert 'Front matter' not in nav_labels(ncx)
    assert 'This book has chapter navigation.' not in xml


def test_the_dtbook_validates_against_the_bundled_dtd(tmp_path):
    """The inline pagenum and front matter markup must stay legal DTBook."""
    if not shutil.which('xmllint'):
        return
    pages = [
        page([('A BOOK TITLE', 200, 60), ('Copyright 2024 by the author.', 500, 30)]),
        page([('CHAPTER I', 200, 30), ('The sentence runs across the', 500, 30)]),
        page([('page turn and ends here.', 500, 30)]),
    ]
    xml, _ncx = build(tmp_path, pages, scandata(['i', '1', '2']))
    (tmp_path / 'book.xml').write_text(xml)
    shutil.copy(join(dirname(__file__), '..', 'hocr', 'daisy', 'daisy_files',
                     'dtbook-2005-3.dtd'), tmp_path / 'dtbook-2005-3.dtd')
    proc = subprocess.run(['xmllint', '--valid', '--noout', 'book.xml'],
                          cwd=str(tmp_path), capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
