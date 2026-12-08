import pytest
from subprocess import check_output, check_call
from os.path import dirname, join

import json
import shutil
import sys

@pytest.mark.usefixtures('pdf_file')
@pytest.mark.usefixtures('pdf_metadata_file')
@pytest.mark.usefixtures('pdf_chocr_file')

def test_pdf_to_hocr(pdf_file, pdf_metadata_file, pdf_chocr_file):
    pdf_file = str(pdf_file)
    pdf_metadata_file = str(pdf_metadata_file)
    pdf_chocr_file = str(pdf_chocr_file)

    basedir = dirname(pdf_file)

    pdf_chocr_out = join(basedir, 'pdf-chocr.html')

    pdf_chocr = check_output(['pdf-to-hocr', '-J', pdf_metadata_file, '-f', pdf_file])

    orig_text = check_output(['xmllint', '--format', pdf_chocr_file])
    pdf_chocr = check_output(['xmllint', '--format', '-'], input=pdf_chocr)

    assert pdf_chocr == orig_text


@pytest.mark.usefixtures('pdf_file')
@pytest.mark.usefixtures('pdf_metadata_file')
@pytest.mark.usefixtures('pdf_chocr_file')
def test_pdf_to_hocr_without_fitz(pdf_file, pdf_metadata_file):
    # PyMuPDF has deprecated the fitz name and will remove it; run with
    # "import fitz" failing and check the output is the same as a normal run.
    pytest.importorskip('pymupdf',
                        reason='this PyMuPDF only provides the fitz name')
    script = shutil.which('pdf-to-hocr')
    args = ['-J', str(pdf_metadata_file), '-f', str(pdf_file)]
    code = ('import runpy, sys; sys.modules["fitz"] = None; '
            'sys.argv = sys.argv[1:]; '
            'runpy.run_path(sys.argv[0], run_name="__main__")')
    without_fitz = check_output([sys.executable, '-c', code, script] + args)
    with_fitz = check_output([sys.executable, script] + args)
    assert without_fitz == with_fitz
