import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from PIL import Image


class PageImageVariants(unittest.TestCase):
    def test_partial_variants(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            page = folder / '242.hocr'
            page.write_text("""<html><body>
<div class='ocr_page' id='page_1' title='image "scan.tiff"; bbox 0 0 80 120; ppageno 0; scan_res 600 600'></div>
</body></html>""")
            for suffix in ('', '.night', '.day.mono'):
                Image.new('RGB', (80, 120), 'orange').save(folder / f'scan{suffix}.tiff')
            book = folder / 'test.epub'
            subprocess.run([
                sys.executable, 'bin/hocr-to-epub-fxl', '--jobs', '1',
                '--doc-title', 'Test', '--doc-identifier', 'test',
                '--doc-modified', '2025-01-01T00:00:00Z',
                '--page-mode', 'color', '--color-image-format', 'webp',
                '--grayscale-image-format', 'png', '--light-mode-marker', 'day',
                '--dark-mode-marker', 'night', '--high-contrast-marker', 'mono',
                '-o', book, page,
            ], cwd=root, check=True)
            with zipfile.ZipFile(book) as epub:
                expected = {
                    'original': '../w/242.webp',
                    'dark': '../w/242.dark-mode.webp',
                    'light-high': '../w/242.light-mode.high-contrast.png',
                }
                opf = ET.fromstring(epub.read('s/content.opf'))
                images = {item.get('href') for item in opf.findall('.//{*}item')
                          if item.get('media-type').startswith('image/')}
                self.assertEqual(images, set(expected.values()))
                self.assertEqual(len(opf.findall('.//{*}itemref')), 1)
                doc = ET.fromstring(epub.read('w/242.xhtml'))
                img = doc.find('.//{*}img')
                self.assertEqual(json.loads(img.get('data-images')), expected)
                self.assertIsNone(img.get('src'))
                for key, href in expected.items():
                    with Image.open(io.BytesIO(epub.read(href[3:]))) as image:
                        self.assertEqual(image.mode, 'L' if key == 'light-high' else 'RGB')
                self.assertNotIn(b'data-images', epub.read('t/fulltext.xhtml'))
                reader = ET.fromstring(epub.read('index.xhtml'))
                links = {a.text: a.get('href') for a in reader.findall('.//{*}a')}
                self.assertEqual(links['Print View'], 'x/allpages.xhtml?l&c')
                ET.fromstring(epub.read('x/allpages.xhtml'))

    def test_original_lightness_and_cached_threshold_change(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            pages = []
            for n, value in enumerate((0, 102, 153, 255), 1):
                page = folder / f'{n}.hocr'
                pages.append(page)
                page.write_text(f"""<html><body>
<div class='ocr_page' id='page_1' title='image "{n}.tiff"; bbox 0 0 80 120; ppageno 0; scan_res 600 600'></div>
</body></html>""")
                Image.new('L', (80, 120), value).save(folder / f'{n}.tiff')
            book = folder / 'test.epub'
            for fmt, options, lower, upper in [
                ('xhtml', [], 40, 60),
                ('svg', ['--lightness-threshold-lower', '45'], 45, 55),
                ('xhtml', ['--lightness-threshold-upper', '65'], 35, 65),
                ('svg', ['--lightness-threshold-lower', '35', '--lightness-threshold-upper', '55'], 35, 55),
                ('xhtml', ['--lightness-threshold', '42'], 42, 58),
            ]:
                subprocess.run([
                    sys.executable, 'bin/hocr-to-epub-fxl', '--jobs', '1',
                    '--doc-title', 'Test', '--doc-identifier', 'test',
                    '--doc-modified', '2025-01-01T00:00:00Z',
                    '--image-format', 'png', '--text-format', fmt,
                    '--image-color-levels', '45x100', *options, '-o', book, *pages,
                ], cwd=root, check=True)
                with zipfile.ZipFile(book) as epub:
                    reader = ET.fromstring(epub.read('index.xhtml'))
                    info = json.loads(reader.find(".//*[@id='page-lightness']").text)
                    self.assertEqual(info, {'lower': lower, 'upper': upper, 'pages': [0, 40, 60, 100]})
                    for n, value in enumerate(info['pages'], 1):
                        doc = ET.fromstring(epub.read(f'w/{n}.{fmt}'))
                        image = doc.find('.//*[@data-images]')
                        self.assertEqual(float(image.get('data-lightness')), value)
                        self.assertEqual(image.get('data-original-theme'),
                                         'dark' if value < lower else 'light' if value > upper else 'neutral')
