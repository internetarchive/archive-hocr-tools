# Add EPUB page image variants

> modify the python script bin/hocr-to-epub-fxl and maybe the HTML file hocr/data/svg-ebook-reader.html
>
> the epub generator (hocr-to-epub-fxl) should support multiple "variants" of page images:
>
> - lightmode: black/gray/dark-colored text on white ground
> - darkmode: white/gray/light-colored text on black ground
> - lightmode+highcontrast: black text on white ground
> - darkmode+highcontrast: white text on black ground
>
> the lightmode+highcontrast variant is good for printing with monochrome laser printers, because gray text on white ground is hard to read (low contrast), and because the original print's dither pattern interferes with the reproduction print's dither pattern (more visual noise)
>
> the other modes are good for "screen" use (computer displays), to produce a consistent color theme across the whole book. some books have like 90% lightmode pages and 10% darkmode pages, which may look "good" to some people, but i dont like this style, especially when i want to read a book in darkmode ("in my dark room, in the middle of the night")
>
> so by default, my epub reader should select the "page image variants" according to the system color theme (lightmode versus darkmode), and only optionally it should show the original book's color theme via the hotkey "L", which cycles between 3 modes:
>
> 1. use the opposite of the system color theme (on the first press of "L")
> 2. use the original book's color theme (on the second press of "L")
> 3. use the system color theme (on the third press of "L") (back to the default mode)
>
> the current mode state should be owned by the index.xhtml file of our epub reader, which should pass this state to the page iframes where the corresponding page images are loaded. i want to avoid duplicating the page HTML files, because here we change only the page images, but the page text stays exactly the same.
>
> passing the color theme from  our epub reader's index.xhtml file to a page html file could be implemented by passing a query string in the URL hash like `<iframe src="w/100.xhtml#mode=dark&contrast=high"/>`. ideally the page html file should detect a non-default color theme as soon as possible, to avoid loading the wrong (default) page image first and only later switching to the correct page image. ideally the page html file should load only the correct page image.
>
> the epub generator (hocr-to-epub-fxl) generates the epub files from hocr files, and the hocr files declare the page images like
>
> 090-ocr/242.hocr
> ```xml
>   <div class='ocr_page' id='page_1' title='image "../055-merge-scans/242.tiff"; bbox 0 0 4467 5740; ppageno 0; scan_res 600 600'>
> ```
>
> the "variant page images" are stored in the image dir alongside the original page images like
> ```
> $ ls 055-merge-scans/242*tiff
> 055-merge-scans/242.light-mode.high-contrast.tiff
> 055-merge-scans/242.tiff
> ```
>
> these variant source images should be compressed (like the original page images) and stored in the EPUB image directory (along the compressed original page images), so our epub reader can use the variant page images
>
> the filename markers `light-mode` and `high-contrast` are default values, and the user should be able to override them via CLI arguments to the epub generator (hocr-to-epub-fxl)
>
> note: for "high-contrast" variants, we can use higher compression levels. usually this means switching from the "color page" compression settings to the "grayscale page" compression settings

<details><summary>12 previous messages</summary>

> I’ll trace how the generator packages images and how the reader loads pages, then wire in variant selection and test which images the browser requests.
>
> <details><summary>Explored a file, 5 searches, 3 lists, ran 4 commands</summary>
>
> <details><summary>Explored 2 searches, a list</summary>
>
> - Searched for `image|gray|compress|manifest` in `hocr-to-epub-fxl`
> - Searched for `iframe|keydown|theme|dark|print` in `svg-ebook-reader.html`
> - Listed files
>
> </details>
>
> - Ran `grep -nE '^def |img_path|img_data|image_href|<image |iframe-page-key|img_src' bin/hocr-to-epub-fxl; sed -n '135,220p;260,345p' hocr/data/svg-ebook-reader.html; python --version; which python3.13 chromium; ls hocr/data`
>
> <details><summary>Explored a file, 3 searches, 2 lists</summary>
>
> - Searched for `<img|image_format|page_mode|spread` in `hocr-to-epub-fxl`
> - Read `./hocr/data/svg-ebook-reader.html`
> - Listed files
> - Searched for `env`
> - Listed files in `tests`
> - Searched for `epub`
>
> </details>
>
> - Ran `grep -nE 'invert|prefers-color|epub_page_image_path|PAGE_JS|script>|svg_data_list|page_num|hocrfile' bin/hocr-to-epub-fxl | grep -E '^([46-9]..|1[01]..|19..|23..|25..):'; sed -n '1896,1927p;2340,2384p;2570,2599p' bin/hocr-to-epub-fxl; python bin/hocr-to-epub-fxl --help 2>&1 | head; python -c 'import playwright' ; git status --short`
>
> - Ran `sed -n '947,966p;2299,2317p;583,608p;755,772p;1829,1862p' bin/hocr-to-epub-fxl; grep -nE 'iframe|SCRIPT|_script|_js|page_base|hocrfile' bin/hocr-to-epub-fxl | grep -E '^([34][0-9][0-9]|[67]..|1[12]..)'; ls /nix/store | grep -E 'python.*(env$|lxml|playwright)' | head -30; cat shell.nix | head -60; git diff --stat`
>
> - Ran `grep -nE 'READER_KEYS|page_basenames =|page_base|page_num|hocrfile' bin/hocr-to-epub-fxl | grep -E 'READER_KEYS|page_basenames =|^4'; sed -n '412,518p' bin/hocr-to-epub-fxl | grep -E 'args|page_|hocr'; git diff --stat; cat shell.nix | head -45; for d in /nix/store/*-python3-3.14.*-env; do p=$d/lib/python3.14/site-packages; if test -d $p/lxml && test -d $p/PIL && test -d $p/numpy; then echo $d; fi; if test -d $p/playwright; then echo playwright=$d; fi; done > /tmp/hocr-envs; head /tmp/hocr-envs`
>
> </details>
>
> The generator already has a compression cache and separate settings for color, grayscale, and binary pages. I’ll reuse those and keep one OCR layer per page. I also found that the reader currently inverts every page in dark mode, which would invert a supplied dark image a second time.
>
> <details><summary>Explored a file, 3 searches, ran 4 commands</summary>
>
> <details><summary>Explored a file, 2 searches</summary>
>
> - Read `/tmp/hocr-envs`
> - Searched for `^import |^from ` in `hocr-to-epub-fxl`
> - Searched for `page-mode|DEFAULT_PAGE_MODE` in `hocr-to-epub-fxl`
>
> </details>
>
> - Ran `for d in $(grep '^/' /tmp/hocr-envs); do ls "$d"/lib/python*/site-packages/doxapy* 2>/dev/null | head -1; done; sed -n '88,116p;421,440p;740,755p;1643,1655p' bin/hocr-to-epub-fxl; grep -nE 'script|CDATA' hocr/data/svg-ebook-reader.html; grep -n 'parser.add_argument' bin/hocr-to-epub-fxl | head`
>
> - Ran `echo $(grep '^/' /tmp/hocr-envs | head -1)/bin/python >/tmp/hpy; $(cat /tmp/hpy) bin/hocr-to-epub-fxl --help | head; sed -n '2750,2774p;1863,1893p' bin/hocr-to-epub-fxl; grep -n 'pragma-once' bin/hocr-to-epub-fxl`
>
> <details><summary>Explored a search</summary>
>
> - Searched for `content_opf\|manifest_items` in `hocr-to-epub-fxl`
>
> </details>
>
> - Ran `cat > /tmp/editfxl.py <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> def replace(a,b):
>  global s
>  assert a in s,a
>  s=s.replace(a,b)
> def cut(a,b,c):
>  global s
>  i=s.index(a); j=s.index(b,i)
>  s=s[:i]+c+s[j:]
> i=s.index('def process_page(')
> j=s.index('    # --- find page image',i)
> k=s.index('    page_base =',j)
> l=s.index('    is_binary_page',k)
> m=s.index('    # TODO? cleanup',l)
> s=s[:i]+'''def page_images(hocrfile, args):
>     """Plan the same resources for the OPF manifest and the page worker."""
> '''+s[j:k].replace('        pass\n','')+s[k:l]+'''    stem, ext = os.path.splitext(page_image_path)
>     images = {"original": (page_image_path, page_mode, get_image_format(page_num, args))}
>     for theme, marker in (("light", args.light_mode_marker), ("dark", args.dark_mode_marker)):
>         for high in (False, True):
>             suffix = marker + ("." + args.high_contrast_marker if high else "")
>             source = f"{stem}.{suffix}{ext}"
>             if not os.path.isfile(source):
>                 continue
>             key = theme + ("-high" if high else "")
>             if high and page_mode == "color":
>                 images[key] = (source, "grayscale", args.grayscale_image_format)
>             else:
>                 images[key] = (source, page_mode, images["original"][2])
>     return images
>
>
> def image_name(base, key, image_format):
>     suffix = "" if key == "original" else "." + key.replace("-high", "-mode.high-contrast")
>     if key in ("light", "dark"):
>         suffix += "-mode"
>     return f"{base}{suffix}.{image_format}"
>
>
> def compress_page_image(page_image_path, page_mode, args):
> '''+s[l:m]+'''    return img_data, page_w, page_h
>
>
> '''+s[i:j].replace('process_page(hocrfile, args)','process_page(hocrfile, args, images)').replace('compress WebP (cached) and build SVG','compress images and build one text layer')+'''    page_base = get_page_base(hocrfile)
>     image_paths = {}
>     compressed = {}
>     for key, (source, mode, image_format) in images.items():
>         data, width, height = compress_page_image(source, mode, args)
>         if key == "original":
>             page_w, page_h = width, height
>         elif (width, height) != (page_w, page_h):
>             raise ValueError(f"Variant dimensions differ from original: {source}")
>         path = f"{args.full_pages_dir}/{image_name(page_base, key, image_format)}"
>         compressed[path] = data
>         image_paths[key] = "../" + path
>
> '''+s[m:]
> cut('    # NOTE range coalescing','    get_text_data_by_text_format','')
> replace('epub_page_image_path,','image_paths,')
> cut('    img_path = f"{args.full_pages_dir}', '    "ensure all exceptions', '''    return svg_path, svg_data, compressed
>
>
> def try_process_page(hocrfile, args, images):
> ''')
> replace('process_page(hocrfile, args))','process_page(hocrfile, args, images))')
> replace('        page_filename_list = []','        plans = [page_images(f, args) for f in hocrfiles]\n        page_filename_list = []')
> cut('            image_format = get_image_format(page_num, args)','        if args.append_pages:', '''            for key, (_, _, fmt) in plans[i].items():
>                 item_id = f"img{i+1}" + ("" if key == "original" else "-" + key)
>                 name = image_name(base, key, fmt)
>                 mime = {"jpg": "jpeg", "group4.tiff": "tiff"}.get(fmt, fmt)
>                 manifest_items.append(f"<item id='{item_id}' href='../{args.full_pages_dir}/{name}' media-type='image/{mime}'/>")
> ''')
> replace('cover_basename = f"{cover_base}.{image_format}"','cover_basename = image_name(cover_base, "original", plans[cover_base_idx]["original"][2])')
> replace('svg_path, svg_data, img_path, img_data = page_result','svg_path, svg_data, compressed = page_result')
> replace('            if img_path and img_data:', '            for img_path, img_data in compressed.items():')
> replace('page_result = process_page(hocrfile, args)','page_result = process_page(hocrfile, args, plans[idx])')
> replace('executor.submit(try_process_page, f, args)','executor.submit(try_process_page, f, args, plans[i])')
> replace("    parser.add_argument(\n        '--image-color-levels'",'''    for marker in ("light-mode", "dark-mode", "high-contrast"):
>         parser.add_argument(
>             f"--{marker}-marker", default=marker,
>             help=f"source filename marker for {marker} images (default: %(default)s)",
>         )
>     parser.add_argument(
>         '--image-color-levels\'''' )
> cut('    # invert colors in dark mode','    if page is None:', '''    svg_buf.write('</style>\\n')
>     svg_buf.write(
>         f'<image x="0" y="0" width="{page_w}" height="{page_h}" '
>         f'preserveAspectRatio="none" {image_attributes(image_paths)}/>\\n'
>     )
>     svg_buf.write(PAGE_IMAGES_JS)
>
> ''')
> cut('    # invert image colors in dark mode','    # monospace fonts','')
> cut('    # img.page\n','    if page is None:', '''    html_buf.write(f'<img class="page" alt="" {image_attributes(image_paths)} '
>                    f'style="width: {page_w}px; height: {page_h}px; pointer-events: none"/>\\n')
>     html_buf.write(PAGE_IMAGES_JS)
>
> ''')
> cut("        html_buf.write(b'@media (prefers-color-scheme: dark)", "        html_buf.write(b'div.p,", '')
> replace('"s", "f", "e", "d"','"s", "f", "e", "d", "l"')
> replace('event.metaKey || event.shiftKey','event.metaKey || (event.shiftKey && key !== "l")')
> replace('# Local file URLs', '''def image_attributes(paths):
>     # Keep URLs inert until the frame knows its mode, even during speculative parsing.
>     return f'data-images="{escape_attr(json.dumps(paths))}"'
>
>
> PAGE_IMAGES_JS = """
> <script type="application/javascript" class="pragma-once">
> // <![CDATA[
> (() => {
>   const scheme = matchMedia("(prefers-color-scheme: dark)");
>   function selectImages(printing = false) {
>     const params = new URLSearchParams(location.hash.slice(1));
>     const mode = printing ? "light" : params.get("mode") || (scheme.matches ? "dark" : "light");
>     const high = printing || params.get("contrast") === "high";
>     for (const image of document.querySelectorAll("[data-images]")) {
>       const paths = JSON.parse(image.dataset.images);
>       const opposite = mode === "dark" ? "light" : "dark";
>       let path = paths.original;
>       let invert = false;
>       if (mode === "light" || mode === "dark") {
>         const exact = high && paths[mode + "-high"];
>         const reverse = high && paths[opposite + "-high"];
>         path = exact || reverse || paths[mode] || paths[opposite] || paths.original;
>         invert = path === reverse || path === paths[opposite] ||
>                  (path === paths.original && mode === "dark");
>       }
>       image.style.filter = invert ? "invert() hue-rotate(180deg)" : "none";
>       const attr = image.localName === "image" ? "href" : "src";
>       if (image.getAttribute(attr) !== path) image.setAttribute(attr, path);
>     }
>   }
>   document.addEventListener("DOMContentLoaded", () => selectImages());
>   window.addEventListener("hashchange", () => selectImages());
>   scheme.addEventListener("change", () => selectImages());
>   window.addEventListener("beforeprint", () => selectImages(true));
>   window.addEventListener("afterprint", () => selectImages());
> })();
> // ]]>
> </script>
> """
>
>
> # Local file URLs''')
> replace('        # remove all images','        text_html_data = text_html_data.replace(PAGE_IMAGES_JS.encode(), b"")\n        # remove all images')
> p.write_text(s)
> PY
> python /tmp/editfxl.py; python -m py_compile bin/hocr-to-epub-fxl; grep -n 'epub_page_image_path\|image_paths\|plans =' bin/hocr-to-epub-fxl`
>
> - Ran `python - <<'PY'
> from pathlib import Path
> p=Path('hocr/data/svg-ebook-reader.html')
> s=p.read_text().replace('  function createIframe', '''  const systemDark = matchMedia('(prefers-color-scheme: dark)');
>   const highContrast = new URLSearchParams(location.search).get('contrast') === 'high';
>   let theme = 'system';
>
>   function imageHash() {
>     const dark = theme === 'system' ? systemDark.matches : !systemDark.matches;
>     const mode = theme === 'original' ? 'original' : dark ? 'dark' : 'light';
>     return '#mode=' + mode + (highContrast ? '&contrast=high' : '');
>   }
>
>   function updateImages() {
>     for (const frame of viewer.querySelectorAll('iframe')) {
>       if (frame.src && frame.src !== 'about:blank') {
>         frame.src = frame.src.split('#')[0] + imageHash();
>       }
>     }
>   }
>   systemDark.addEventListener('change', updateImages);
>
>   function createIframe''').replace("svgFiles[index] + '?spread'", "svgFiles[index] + '?spread' + imageHash()").replace("svgFiles[currentPage - 1] || ''","svgFiles[currentPage - 1] + imageHash()").replace("    else return false;\n    return true;", """    else if (key === 'l') {
>       theme = theme === 'system' ? 'opposite' : theme === 'opposite' ? 'original' : 'system';
>       updateImages();
>     } else return false;
>     return true;""").replace('e.metaKey || e.shiftKey','e.metaKey || (e.shiftKey && e.key !== "L")')
> p.write_text(s)
> PY
> mkdir -p /tmp/fxl
> $(cat /tmp/hpy) - <<'PY'
> from PIL import Image
> for i in range(1,4):
>  for suffix in ('','.light-mode','.dark-mode','.light-mode.high-contrast','.dark-mode.high-contrast'):
>   Image.new('RGB',(100,150),'orange').save(f'/tmp/fxl/{i}{suffix}.tiff')
>  open(f'/tmp/fxl/{i}.hocr','w').write(f"""<html><body><div class='ocr_page' id='page_1' title='image "{i}.tiff"; bbox 0 0 100 150; ppageno 0; scan_res 600 600'></div></body></html>""")
> PY
> cat >/tmp/genfx <<'SH'
> $(cat /tmp/hpy) bin/hocr-to-epub-fxl --page-mode color --color-image-format webp --grayscale-image-format png --doc-title Test --jobs 1 --output-unpacked -o /tmp/fxl/book /tmp/fxl/*.hocr "$@"
> SH
> bash /tmp/genfx 2>&1 | tail -15; ls /tmp/fxl/book; grep -nE 'image_format|page_mode' bin/hocr-to-epub-fxl | grep -E '^5|^4'; head -1 /tmp/hocr-envs`
>
> </details>
>
> The generator now packages the variants it finds. I’m testing the reader in Chromium with different output formats for normal and high-contrast images, so I can check both the requested URLs and the compression settings.
>
> <details><summary>Ran 5 commands</summary>
>
> - Ran `sed -i 's/--doc-title/--doc-modified 2025-01-01T00:00:00Z --doc-title/' /tmp/genfx; bash /tmp/genfx 2>&1 | tail -15; find /tmp/fxl/book -type f | head; echo $(head -1 /tmp/hocr-envs | cut -d= -f2)/bin/python >/tmp/pwpy; $(cat /tmp/pwpy) -c 'from playwright.sync_api import sync_playwright'; git diff --check | head`
> - Ran `sed -i 's/--doc-title/--doc-identifier test --doc-title/' /tmp/genfx; bash /tmp/genfx 2>&1 | tail -15; find /tmp/fxl/book -type f | head; sed -n '292,342p' bin/hocr-to-epub-fxl`
> - Ran `cat >/tmp/checkfx.py <<'PY'
> from playwright.sync_api import sync_playwright
> import shutil
> with sync_playwright() as pw:
>  b=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--no-sandbox'])
>  p=b.new_page(color_scheme='dark')
>  p.on('pageerror',lambda e: print('ERROR',e))
>  requests=[]
>  p.on('request',lambda r: requests.append(r.url.split('/')[-1]) if r.resource_type=='image' else None)
>  p.goto('file:///tmp/fxl/book/index.xhtml')
>  p.wait_for_timeout(300)
>  print(requests, [f.url for f in p.frames])
>  assert requests==['1.dark-mode.webp']
>  for key,target in [('l','1.light-mode.webp'),('L','1.webp'),('l','1.dark-mode.webp'),('f','2.dark-mode.webp')]:
>   p.frames[1].locator('body, svg').first.press(key)
>   p.wait_for_timeout(240)
>   print(p.frames[1].url,requests)
>   assert p.frames[1].locator('[data-images]').first.evaluate('(i)=>i.getAttribute("src")||i.getAttribute("href")').endswith(target)
>  p.emulate_media(color_scheme='light')
>  p.wait_for_timeout(250)
>  print(requests)
>  p.goto('file:///tmp/fxl/book/x/allpages.xhtml#mode=light&contrast=high')
>  p.wait_for_timeout(250)
>  print(requests)
> PY
> $(cat /tmp/pwpy) /tmp/checkfx.py 2>&1 | head -20; grep 'data-images' /tmp/fxl/book/w/1.xhtml | head; grep -n 'img.page\|\.page >' bin/hocr-to-epub-fxl | head -20`
> - Ran `$(cat /tmp/pwpy) /tmp/checkfx.py 2>&1 | tail -14`
> - Ran `sed -n '109,130p' hocr/data/svg-ebook-reader.html; sed -n '540,558p;971,1015p;1660,1680p' bin/hocr-to-epub-fxl; git diff --stat; ls tests | head; grep -n 'image_format\|page_mode' bin/hocr-to-epub-fxl | grep get_image_format`
>
> </details>
>
> Chromium requested only the dark variant on first load. I also verified the three `L` presses from inside the iframe, page navigation, and a live system-theme change. I’ll add a print link so the light high-contrast images can finish loading before the print dialog opens.
>
> <details><summary>Explored a file, 4 searches, ran 4 commands</summary>
>
> - Ran `sed -n '1654,1668p;619,669p' bin/hocr-to-epub-fxl; grep -nE 'get_image_format|process_page\(' bin/hocr-to-epub-fxl; sed -n '1,50p' hocr/data/svg-ebook-reader.html; git diff -U1 bin/hocr-to-epub-fxl | grep '^@@'`
>
> - Ran `cat >/tmp/refinefx.py <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> a=s.index('    page_base =',s.index('def page_images'))
> b=s.index('    for theme,',a)
> s=s[:a]+'''    page_mode = get_page_mode(get_page_num(get_page_base(hocrfile)), args)
>     stem, ext = os.path.splitext(page_image_path)
>     images = {"original": (page_image_path, page_mode)}
> '''+s[b:]
> a=s.index('            if high and page_mode')
> b=s.index('def compress_page_image',a)
> s=s[:a]+'''            mode = "grayscale" if high and page_mode == "color" else page_mode
>             images[key] = (source, mode)
>     return images
>
>
> IMAGE_SUFFIXES = {
>     "original": "",
>     "light": ".light-mode",
>     "dark": ".dark-mode",
>     "light-high": ".light-mode.high-contrast",
>     "dark-high": ".dark-mode.high-contrast",
> }
>
>
> def image_name(base, key, mode, args):
>     return f"{base}{IMAGE_SUFFIXES[key]}.{get_image_format(mode, args)}"
>
>
> '''+s[b:]
> s=s.replace('for key, (source, mode, image_format) in images.items():','for key, (source, mode) in images.items():').replace('image_name(page_base, key, image_format)','image_name(page_base, key, mode, args)').replace('for key, (_, _, fmt) in plans[i].items():','for key, (_, mode) in plans[i].items():').replace('name = image_name(base, key, fmt)','name = image_name(base, key, mode, args)\n                fmt = get_image_format(mode, args)').replace('plans[cover_base_idx]["original"][2])','plans[cover_base_idx]["original"][1], args)')
> a=s.index('def get_image_format(')
> b=s.index('def image_format_is_multi_threaded',a)
> s=s[:a]+'''def get_image_format(page_mode, args):
>     return getattr(args, f"{page_mode}_image_format")
>
>
> '''+s[b:]
> for mode in ('binary','color','grayscale'):
>  s=s.replace(f'        image_format = args.{mode}_image_format\n        image_save_speed', '        image_save_speed')
> s=s.replace('    if is_grayscale_page:\n        image_save_speed','    image_format = get_image_format(page_mode, args)\n    if is_grayscale_page:\n        image_save_speed')
> s=s.replace('    return f\'data-images="{escape_attr(json.dumps(paths))}"\'','''    return f'data-images="{escape_attr(json.dumps(paths))}"' ''').replace(")}\"' \n",")}\"'\n")
> s=s.replace('    svg_buf.write(PAGE_IMAGES_JS)','    svg_buf.write(PAGE_IMAGES_JS)').replace('    # assert PIL.features.check(args.image_format), f"PIL does not support image_format {args.image_format!r}"\n','')
> s=s.replace('    page_w, page_h = None, None\n','')
> s=s.replace('    # --- find page image ---','    # --- find page image ---')
> s=s.replace('    # img.page\n','')
> s=s.replace('        a = b\'<a href="OEBPS/allpages.xhtml"\'','        a = b\'<a href="OEBPS/allpages.xhtml\'').replace('        b = b\'<a href="\' + args.aggregate_dir.encode("utf8") + b\'/allpages.xhtml"\'','        b = b\'<a href="\' + args.aggregate_dir.encode("utf8") + b\'/allpages.xhtml\'').replace("b'/allpages.xhtml'\n        reader_html_data = reader_html_data.replace(a, b, 1)","b'/allpages.xhtml'\n        reader_html_data = reader_html_data.replace(a, b)")
> s=s.replace('    # # invert image colors in dark mode','    # # invert image colors in dark mode')
> a=s.index('    # # invert image colors')
> s=s[:a]+s[s.index('    html_buf.write(ocr_layer_css',a):]
> s=s.replace('def image_attributes(paths):','def image_attributes(paths, attr):').replace('    # Keep URLs inert', '''    # Books without alternatives retain a static image in non-scripted readers.
>     fallback = f'{attr}="{escape_attr(paths["original"])}" ' if len(paths) == 1 else ""
>     # Keep URLs inert''').replace("    return f'data-images=", "    return fallback + f'data-images=")
> s=s.replace('image_attributes(image_paths)', 'image_attributes(image_paths, "href")',1).replace('image_attributes(image_paths)', 'image_attributes(image_paths, "src")')
> p.write_text(s)
> p=Path('hocr/data/svg-ebook-reader.html')
> s=p.read_text().replace('  <a href="OEBPS/fulltext.xhtml">','  <a href="OEBPS/allpages.xhtml#mode=light&amp;contrast=high">Print View</a>\n  <a href="OEBPS/fulltext.xhtml">')
> p.write_text(s)
> PY
> python /tmp/refinefx.py; bash /tmp/genfx --jobs 2 --binary-image-format webp 2>&1 | tail -10; grep 'Print View' /tmp/fxl/book/index.xhtml; git diff --check; grep -n 'page_mode\|PAGE_MODE_VALUES' bin/hocr-to-epub-fxl | head -15`
>
> - Ran `bash /tmp/genfx --jobs 2 --binary-image-format webp && $(cat /tmp/pwpy) /tmp/checkfx.py`
>
> <details><summary>Explored a file, 4 searches</summary>
>
> - Searched for `Print View` in `index.xhtml`
> - Searched for `image_format|allpages.xhtml` in `hocr-to-epub-fxl`
> - Read `./conftest.py`
> - Searched for `pragma-once\|data-images` in `allpages.xhtml`
> - Searched for `img|image` in `fulltext.xhtml`
>
> </details>
>
> - Ran `$(cat /tmp/hpy) -c 'import pytest' ; bash /tmp/genfx --text-format svg 2>&1 | tail -10; head -10 /tmp/fxl/book/w/1.svg | cut -c1-150; grep -n 'svgFiles =' /tmp/fxl/book/index.xhtml; grep -n 'image\|src' hocr/data/fitToWidth.js | head; git diff --check`
>
> </details>
>
> The parallel build passed, and Print View requested only the light high-contrast files for all three test pages. I’ll add a regression test for custom filename markers, missing variants, and the EPUB manifest.
>
> <details><summary>Explored a file, 2 searches, ran 6 commands</summary>
>
> - Ran `cat > tests/test_hocr_to_epub_fxl.py <<'PY'
> import io
> import json
> from pathlib import Path
> import subprocess
> import sys
> import tempfile
> import unittest
> import xml.etree.ElementTree as ET
> import zipfile
>
> from PIL import Image
>
>
> class PageImageVariants(unittest.TestCase):
>     def test_partial_variants(self):
>         root = Path(__file__).resolve().parents[1]
>         with tempfile.TemporaryDirectory() as directory:
>             folder = Path(directory)
>             page = folder / '242.hocr'
>             page.write_text("""<html><body>
> <div class='ocr_page' id='page_1' title='image "scan.tiff"; bbox 0 0 80 120; ppageno 0; scan_res 600 600'></div>
> </body></html>""")
>             for suffix in ('', '.night', '.day.mono'):
>                 Image.new('RGB', (80, 120), 'orange').save(folder / f'scan{suffix}.tiff')
>             book = folder / 'test.epub'
>             subprocess.run([
>                 sys.executable, 'bin/hocr-to-epub-fxl', '--jobs', '1',
>                 '--doc-title', 'Test', '--doc-identifier', 'test',
>                 '--doc-modified', '2025-01-01T00:00:00Z',
>                 '--page-mode', 'color', '--color-image-format', 'webp',
>                 '--grayscale-image-format', 'png', '--light-mode-marker', 'day',
>                 '--dark-mode-marker', 'night', '--high-contrast-marker', 'mono',
>                 '-o', book, page,
>             ], cwd=root, check=True)
>             with zipfile.ZipFile(book) as epub:
>                 expected = {
>                     'original': '../w/242.webp',
>                     'dark': '../w/242.dark-mode.webp',
>                     'light-high': '../w/242.light-mode.high-contrast.png',
>                 }
>                 opf = ET.fromstring(epub.read('s/content.opf'))
>                 images = {item.get('href') for item in opf.findall('.//{*}item')
>                           if item.get('media-type').startswith('image/')}
>                 self.assertEqual(images, set(expected.values()))
>                 self.assertEqual(len(opf.findall('.//{*}itemref')), 1)
>                 doc = ET.fromstring(epub.read('w/242.xhtml'))
>                 img = doc.find('.//{*}img')
>                 self.assertEqual(json.loads(img.get('data-images')), expected)
>                 self.assertIsNone(img.get('src'))
>                 for key, href in expected.items():
>                     with Image.open(io.BytesIO(epub.read(href[3:]))) as image:
>                         self.assertEqual(image.mode, 'L' if key == 'light-high' else 'RGB')
>                 self.assertNotIn(b'data-images', epub.read('t/fulltext.xhtml'))
> PY
> $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py 2>&1 | tail -20; grep -n 'get_page_base\|page_base =' bin/hocr-to-epub-fxl | head; git diff --check`
>
> <details><summary>Explored a file, 2 searches</summary>
>
> - Read `/tmp/fxl/book/index.xhtml`
> - Searched for `height\|spread` in `svg-ebook-reader.html`
> - Searched for `xmlns\|<image ` in `1.svg`
>
> </details>
>
> - Ran `cat >/tmp/checkspread.py <<'PY'
> from playwright.sync_api import sync_playwright
> import shutil
> with sync_playwright() as pw:
>  b=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--no-sandbox'])
>  for folder in ('book','xhtml'):
>   p=b.new_page(color_scheme='dark')
>   p.on('pageerror',lambda e: print('ERROR',e))
>   p.goto('file:///tmp/fxl/'+folder+'/index.xhtml?contrast=high#2')
>   p.locator('#toggleMode').click()
>   p.wait_for_timeout(450)
>   for suffix in ('dark-mode.high-contrast.png','light-mode.high-contrast.png','webp'):
>    urls=[f.locator('[data-images]').evaluate('(i)=>i.getAttribute("src")||i.getAttribute("href")') for f in p.frames[1:]]
>    print(folder,urls)
>    assert sorted(urls)==['../w/'+str(i)+'.'+suffix for i in [2,3]]
>    p.keyboard.press('l')
>    p.wait_for_timeout(150)
>   p.locator('text=Print View').click()
>   p.wait_for_timeout(250)
>   assert p.locator('[data-images]').evaluate_all('(imgs)=>imgs.filter(i=>(i.getAttribute("src")||i.getAttribute("href")||"").endsWith("light-mode.high-contrast.png")).length')==3
> PY
> bash /tmp/genfx -o /tmp/fxl/xhtml; git diff --check`
>
> - Ran `$(cat /tmp/pwpy) /tmp/checkspread.py`
>
> - Ran `python - <<'PY'
> import xml.etree.ElementTree as E
> for f in ('book','xhtml'):
>  try: E.parse('/tmp/fxl/'+f+'/x/allpages.xhtml')
>  except Exception as e: print(e)
> PY
> sed -n '93,108p' /tmp/fxl/book/x/allpages.xhtml | cut -c1-120; grep -n '<?xml\|<body\|<svg' /tmp/fxl/book/x/allpages.xhtml | cut -c1-80`
>
> - Ran `python - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> a=s.index('            # no. chromium ignores extra xml')
> b=s.index('            svg_data = re.sub',a)
> s=s[:a]+'''            # Embedded SVG must not introduce another XML declaration.
>             svg_data = re.sub(rb"^<\\?xml .*?\\?>\\s*", b"", svg_data)
> '''+s[b:]
> s=s.replace("re.sub(rb'<img.+?>', b\"\", text_html_data)","re.sub(rb'<(?:img|image)\\s[^>]*>', b\"\", text_html_data)")
> s=s.replace('        # xml_header = b\'<?xml version="1.0" encoding="UTF-8"?>\\n\'\n','')
> p.write_text(s)
> PY
> bash /tmp/genfx --text-format svg; python -c "import xml.etree.ElementTree as E; E.parse('/tmp/fxl/book/x/allpages.xhtml')"; git diff --check`
>
> - Ran `$(cat /tmp/pwpy) /tmp/checkspread.py`
>
> </details>
>
> The spread test caught an XML error in the combined SVG print view. Each embedded page included its own XML declaration. I removed those declarations from the combined file and am rerunning the browser checks.
>
> <details><summary>Ran a command</summary>
>
> - Ran `$(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py; git diff --check; git status --short -- bin/hocr-to-epub-fxl hocr/data/svg-ebook-reader.html tests/test_hocr_to_epub_fxl.py`
>
> </details>
</details>

Implemented page image variants in `bin/hocr-to-epub-fxl` and `hocr/data/svg-ebook-reader.html`.

The generator automatically discovers and compresses these sibling files:

- `242.light-mode.tiff`
- `242.dark-mode.tiff`
- `242.light-mode.high-contrast.tiff`
- `242.dark-mode.high-contrast.tiff`

High-contrast variants of color pages use grayscale compression settings. All variants share one OCR text layer per page.

**Reader behavior**

- Defaults to the system color theme.
- **L** cycles through opposite theme → original → system theme.
- **Print View** opens all pages in light mode with high contrast.
- `index.xhtml?contrast=high` enables high contrast for screen reading.

Missing variants fall back to available images, using CSS inversion when necessary. Variant selection requires JavaScript.

**New CLI options**

```sh
--light-mode-marker light-mode
--dark-mode-marker dark-mode
--high-contrast-marker high-contrast
```

**Verification:** The regression test passed. Chromium tests also passed for single-page reading, two-page spreads, XHTML and SVG output, theme switching, and Print View. I confirmed that initial loading requests only the selected variant.

> > index.xhtm&#x6C;*?*&#x63;ontrast=high enables high contrast for screen reading.
>
> aah, so we can pass query strings to HTML files via the `?` operator. interesting! so we should also use this interface to pass state from the EPUB reader's index.xhtml file to a page HTML file like `<iframe src="w/100.xhtml?mode=dark&contrast=high"/>`
>
> also, the current reader state should be synchronized with the reader URL (`index.xhtml?query` with the file protocol and `/subdir_path/?query` with the http protocol)
>
> also, we should use compact keys and values, ideally single chars, so `mode=light` becomes `m=l`, `contrast=high` becomes `c=h`, etc. the "original mode" should be reachable by `m=o` ("use the original book's color theme, which may be a mix of lightmode on some pages and darkmode on other pages)
>
> also, we should move the page number to a query parameter like `p=123`. currently the page number is stored in the URL hash like `index.xhtml#123` or `/subdir_path/#123`, but that becomes ugly when we add a query string (`index.xhtml?query#123`), because the page number should always be the first query parameter like `index.xhtml?p=123&m=l&c=h`
>
> or to make the query string even more compact, we could use "key only items" like `index.xhtml?123&l&h` (page 123, light mode, high contrast). yes, actually i like this "key only items" version of the query string format best, because this is the most compact query string format
>
> also, the page html files in "standalone mode" (when they are the main document in the browser, not embedded via iframe) then the "L" hotkey should work to cycle the color modes
>
> Response annotation
>
> > index.xhtml?contrast=high enables high contrast for screen reading.

<details><summary>6 previous messages</summary>

> I’ll switch the reader and page frames to compact query strings, then test URL restoration and the standalone `L` shortcut over both `file:` and HTTP.
>
> <details><summary>Ran 3 commands</summary>
>
> - Ran `sed -n '135,385p' hocr/data/svg-ebook-reader.html; sed -n '626,717p' bin/hocr-to-epub-fxl; grep -nE 'location\.(hash|search)|\?spread|#mode|history\.' bin/hocr-to-epub-fxl hocr/data/svg-ebook-reader.html; ls /tmp/*py | head`
> - Ran `cat /tmp/genfx; grep -nE 'reader_html_data|iframe-link-click|href=.*#' bin/hocr-to-epub-fxl | head -32; cat /tmp/hpy /tmp/pwpy; ls /tmp/fxl`
> - Ran `cat >/tmp/checkquery.py <<'PY'
> from playwright.sync_api import sync_playwright
> import shutil
> with sync_playwright() as pw:
>  b=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--no-sandbox'])
>  p=b.new_page()
>  p.goto('file:///tmp/fxl/book/index.xhtml')
>  print(p.evaluate("history.replaceState(null,'','?2&d');location.href"))
> PY
> $(cat /tmp/pwpy) /tmp/checkquery.py`
>
> </details>
>
> Chromium allows local files to update the query string without reloading the reader. I’ll use `?123&l&h` for page 123 in light mode with high contrast, `o` for original colors, and `s` for spreads. Omitting the color flag will follow the system theme.
>
> <details><summary>Explored a search, ran 3 commands</summary>
>
> <details><summary>Explored a search</summary>
>
> - Searched for `href=.*page|nav_xhtml_write` in `hocr-to-epub-fxl`
>
> </details>
>
> - Ran `cat >/tmp/queryedit.py <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> a=s.index('PAGE_IMAGES_JS = ')
> b=s.index('    for (const image',a)
> s=s[:a]+'''# Shared by the reader and standalone XHTML/SVG pages. Bare flags avoid
> # URLSearchParams.toString(), which adds an equals sign to empty values.
> READER_QUERY_JS = """
>   const scheme = matchMedia("(prefers-color-scheme: dark)");
>   const params = new URLSearchParams(location.search);
>   const highContrast = params.has("h") || params.get("contrast") === "high";
>   let theme = ["l", "d", "o"].find(flag => params.has(flag)) || "";
>
>   function systemTheme() {
>     return scheme.matches ? "d" : "l";
>   }
>
>   function cycleTheme() {
>     if (theme === "o") theme = "";
>     else if (theme && theme !== systemTheme()) theme = "o";
>     else theme = scheme.matches ? "l" : "d";
>   }
>
>   function stateQuery(page, mode, spread) {
>     const flags = [page, mode, highContrast && "h", spread && "s"].filter(Boolean);
>     return flags.length ? "?" + flags.join("&") : "";
>   }
>
>   function replaceQuery(query, reader = false) {
>     const url = new URL(location.href);
>     url.search = query;
>     if (reader) {
>       url.hash = "";
>       if (url.protocol === "http:" || url.protocol === "https:") {
>         url.pathname = url.pathname.replace(/index[.]xhtml$/, "");
>       }
>     }
>     if (url.href === location.href) return;
>     try {
>       history.replaceState(null, "", url.href);
>     } catch (error) {
>       // Some browsers restrict history changes for local files.
>       if (url.protocol !== "file:" || error.name !== "SecurityError") throw error;
>       location.replace(url.href);
>     }
>   }
> """
>
>
> PAGE_IMAGES_JS = """
> <script type="application/javascript" class="pragma-once">
> // <![CDATA[
> (() => {
> """ + READER_QUERY_JS + """
>   function selectImages(printing = false) {
>     const mode = printing ? "light" : {l: "light", d: "dark", o: "original"}[theme || systemTheme()];
>     const high = printing || highContrast;
> '''+s[b:]
> s=s.replace('  window.addEventListener("hashchange", () => selectImages());','''  if (window.parent === window) {
>     document.addEventListener("keydown", event => {
>       if (event.key.toLowerCase() !== "l" || event.defaultPrevented ||
>           event.altKey || event.ctrlKey || event.metaKey || event.target.isContentEditable ||
>           event.target.closest("input, textarea, select")) return;
>       event.preventDefault();
>       cycleTheme();
>       replaceQuery(stateQuery(null, theme, params.has("s")));
>       selectImages();
>     });
>   }''')
> s=s.replace('  if (location.search === "?spread") {','  const spread = new URLSearchParams(location.search).has("s");\n  if (spread) {').replace('vertical && location.search === "?spread"','vertical && spread').replace('location.search !== "?spread" &&','!spread &&').replace('location.search !== "?spread"', '!new URLSearchParams(location.search).has("s")')
> s=s.replace('        # reader_html_data = importlib.resources.read_binary', '''        reader_html_data = reader_html_data.replace(b"/* READER_QUERY_JS */", READER_QUERY_JS.encode())
>         # reader_html_data = importlib.resources.read_binary''')
> s=s.replace("        html_buf.write('// Send message to parent frame before navigation", """        html_buf.write('if (window.parent === window || !/\\\\.(xhtml|svg)$/.test(link.pathname)) return;\\n')
>         html_buf.write('event.preventDefault();\\n')
>         html_buf.write('// Send message to parent frame before navigation""")
> p.write_text(s)
> p=Path('hocr/data/svg-ebook-reader.html')
> s=p.read_text().replace('allpages.xhtml#mode=light&amp;contrast=high','allpages.xhtml?l&amp;h')
> a=s.index('  let twoPageMode')
> b=s.index('  function createIframe',a)
> s=s[:a]+'''  /* READER_QUERY_JS */
>   let twoPageMode = params.has('s');
>
>   function syncReaderUrl() {
>     replaceQuery(stateQuery(currentPage, theme, twoPageMode), true);
>   }
>
>   function pageUrl(index) {
>     const file = svgFiles[index];
>     return file ? file + stateQuery(null, theme || systemTheme(), twoPageMode) : 'about:blank';
>   }
>
>   function updateImages() {
>     syncReaderUrl();
>     const first = (twoPageMode ? spreadStart() : currentPage) - 1;
>     viewer.querySelectorAll('iframe').forEach((frame, offset) => {
>       const url = pageUrl(first + offset);
>       if (frame.getAttribute('src') !== url) frame.src = url;
>     });
>   }
>   scheme.addEventListener('change', () => {
>     if (!theme) updateImages();
>   });
>
> '''+s[b:]
> s=s.replace("svgFiles[index] ? svgFiles[index] + '?spread' + imageHash() : 'about:blank'",'pageUrl(index)').replace('svgFiles[currentPage - 1] + imageHash()', 'pageUrl(currentPage - 1)').replace('    pageNumberInput.value = currentPage;', '    syncReaderUrl();\n    pageNumberInput.value = currentPage;')
> s=s.replace('  function goToPage(page, fromHash = false) {','  function goToPage(page) {\n    if (!Number.isInteger(page)) page = currentPage;')
> a=s.index('    // update hash')
> b=s.index('  // Page zero',a)
> s=s[:a]+'''  }
>
> '''+s[b:]
> s=s.replace("      theme = theme === 'system' ? 'opposite' : theme === 'opposite' ? 'original' : 'system';","      cycleTheme();")
> a=s.index('  function getPageFromHash')
> b=s.index('  // Only accept navigation',a)
> s=s[:a]+'''  // Accept old numeric bookmarks, then write the page first in the query.
>   const pageFlag = [...params.keys()].find(flag => /^[0-9]+$/.test(flag));
>   const initialPage = Number(pageFlag || location.hash.slice(1));
>   if (Number.isInteger(initialPage) && initialPage >= 1 && initialPage <= totalPages) {
>     currentPage = initialPage;
>   }
>   updateMode();
>
> '''+s[b:]
> a=s.index('      const match = /')
> b=s.index('      else {',a)
> s=s[:a]+'''      const path = new URL(event.data.href).pathname;
>       const index = svgFiles.findIndex(file => new URL(file, location.href).pathname === path);
>       if (index >= 0) goToPage(index + 1);
> '''+s[b:]
> p.write_text(s)
> PY
> python /tmp/queryedit.py; bash /tmp/genfx -o /tmp/fxl/xhtml; bash /tmp/genfx --text-format svg; grep 'link.pathname' /tmp/fxl/xhtml/s/nav.xhtml; git diff --check; grep -n 'spread\|READER_QUERY_JS' bin/hocr-to-epub-fxl | head -15`
>
> - Ran `cat >/tmp/testurls.py <<'PY'
> from playwright.sync_api import sync_playwright
> from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
> import shutil,threading,os
> os.chdir('/tmp/fxl')
> class Handler(SimpleHTTPRequestHandler):
>  def do_GET(self):
>   if self.path.split('?')[0].endswith('/'):self.path=self.path.split('?')[0]+'index.xhtml'
>   super().do_GET()
>  def log_message(self,*a):pass
> server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
> threading.Thread(target=server.serve_forever,daemon=True).start()
> with sync_playwright() as pw:
>  b=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--no-sandbox'])
>  for proto in ['file:///tmp/fxl/',f'http://127.0.0.1:{server.server_port}/']:
>   for folder,ext in [('xhtml','xhtml'),('book','svg')]:
>    base=proto+folder+'/'
>    reader=base+('index.xhtml' if proto.startswith('file') else '')
>    print(reader,flush=True)
>    p=b.new_page(color_scheme='dark')
>    p.set_default_timeout(3000)
>    errors=[]
>    p.on('pageerror',lambda e: errors.append(str(e)))
>    p.goto(reader+'?2&h')
>    def check(url,urls):
>     p.wait_for_timeout(220)
>     assert not errors,errors
>     assert p.url==reader+url,p.url
>     assert [f.url for f in p.frames[1:]]==[base+'w/'+u for u in urls],[f.url for f in p.frames]
>    check('?2&h',[f'2.{ext}?d&h'])
>    p.frames[1].locator('body, svg').first.press('l')
>    check('?2&l&h',[f'2.{ext}?l&h'])
>    p.reload()
>    p.locator('#toggleMode').click()
>    check('?2&l&h&s',[f'{n}.{ext}?l&h&s' for n in (2,3)])
>    p.keyboard.press('L')
>    check('?2&o&h&s',[f'{n}.{ext}?o&h&s' for n in (2,3)])
>    p.keyboard.press('l')
>    check('?2&h&s',[f'{n}.{ext}?d&h&s' for n in (2,3)])
>    p.locator('#toggleMode').click()
>    p.locator('#nextPage').click()
>    check('?3&h',[f'3.{ext}?d&h'])
>    p.locator('text=Print View').click()
>    assert p.url==base+'x/allpages.xhtml?l&h',p.url
>    standalone=base+'w/1.'+ext
>    p.goto(standalone+'?h')
>    for flag,suffix in [('l&','light-mode.high-contrast.png'),('o&','webp'),('','dark-mode.high-contrast.png')]:
>     p.keyboard.press('l')
>     assert p.url==standalone+'?'+flag+'h',p.url
>     assert p.locator('[data-images]').evaluate('(i)=>i.getAttribute("src")||i.getAttribute("href")')=='../w/1.'+suffix
>    assert not errors,errors
>    p.close()
> PY
> $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py; grep -n 'has("s")' bin/hocr-to-epub-fxl`
>
> - Ran `$(cat /tmp/pwpy) /tmp/testurls.py`
>
> </details>
>
> The browser checks passed for local files and HTTP, with both XHTML and SVG pages. Reloading restored the page, theme, contrast, and spread. I also verified that standalone `L` updates the URL and image together.
>
> <details><summary>Ran 3 commands</summary>
>
> - Ran `sed -n '2725,2767p' bin/hocr-to-epub-fxl; git diff --stat; grep -nE 'hash|query|theme|pageUrl' hocr/data/svg-ebook-reader.html; git status --short -- tests/test_hocr_to_epub_fxl.py; grep -n 'READER_QUERY_JS' /tmp/fxl/xhtml/index.xhtml || true`
> - Ran `sed -n '2698,2725p' bin/hocr-to-epub-fxl; cat tests/test_hocr_to_epub_fxl.py | tail -22; git diff --check`
> - Ran `cat >>tests/test_hocr_to_epub_fxl.py <<'PY'
>                 reader = ET.fromstring(epub.read('index.xhtml'))
>                 links = {a.text: a.get('href') for a in reader.findall('.//{*}a')}
>                 self.assertEqual(links['Print View'], 'x/allpages.xhtml?l&h')
>                 ET.fromstring(epub.read('x/allpages.xhtml'))
> PY
> $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py; git diff --check`
>
> </details>
</details>

Implemented compact query strings throughout the EPUB reader. :codex-annotation{index="1" id="211e9123-fd1d-4068-8be9-bc31ad62c8e0"}

| Reader URL | State |
|---|---|
| `index.xhtml?123` | Page 123, system theme |
| `index.xhtml?123&l` | Light mode |
| `index.xhtml?123&d` | Dark mode |
| `index.xhtml?123&o` | Original book colors |
| `index.xhtml?123&l&h` | Light mode, high contrast |
| `index.xhtml?123&d&h&s` | Dark mode, high contrast, spread |

The URL stays synchronized with the reader state. HTTP URLs use the shorter directory form, such as `/books/example/?123&l&h`.

Page iframes use the same compact syntax, such as `w/123.xhtml?l&h`.

**L** now cycles color modes in standalone pages too. Existing numeric hash bookmarks remain supported and automatically convert to the new format.

Verified in Chromium over both `file:` and HTTP, with XHTML and SVG pages. All checks passed.

> nice!
>
> just a small detail we should fix: in our EPUB viewer (the EPUB's index.xhtml file), when i press the "L" hotkey, then cycling the color themes works as expected, but on every change, the page image is first loaded at its original size and only then the "fit to width" scaling is applied. but ideally, the page image should be rendered with the "fit to width" scaling already applied. curiously, this already works when a page HTML file like w/008.xhtml is loaded as the main document (not inside the iframe of the index.xhtml)
>
> another "bug" in our EPUB reader's index.xhtml: currently all changes to the query string are stored in the browser history, but they should not be, because all the EPUB navigation should be done through the GUI of our EPUB reader, and storing every state change in the browser history would be a waste of space. so clicking "back" in the browser should leave the EPUB reader (go back to the page from where the EPUB reader was opened)

<details><summary>2 previous messages</summary>

> I’ll check how iframe navigation affects scaling and browser history, then test that `L` preserves the fitted page and one Back click leaves the reader.
>
> <details><summary>Explored 3 files, a search, ran 3 commands</summary>
>
> <details><summary>Explored 3 files, a search</summary>
>
> - Read `./bin/hocr-to-epub-fxl`
> - Read `./hocr/data/fitToWidth.js`
> - Read `/tmp/genfx`
> - Searched for `Contents\|page1\|\.src =` in `svg-ebook-reader.html`
>
> </details>
>
> - Ran `python - <<'PY'
> from pathlib import Path
> p=Path('hocr/data/svg-ebook-reader.html')
> s=p.read_text()
> a=s.index('  function updateImages()')
> b=s.index('  scheme.addEventListener',a)
> s=s[:a]+'''  // Keep the fitted document and its scroll position when only the image changes.
>   function sendTheme(frame) {
>     frame.contentWindow.postMessage({type: 'reader-theme', theme: theme || systemTheme()}, '*');
>   }
>
>   function updateImages() {
>     syncReaderUrl();
>     viewer.querySelectorAll('iframe').forEach(sendTheme);
>   }
>
>   // Subframe navigations also contribute to the browser's joint session history.
>   function navigateFrame(frame, url) {
>     const target = new URL(url, location.href);
>     frame.dataset.path = target.pathname;
>     frame.style.visibility = 'hidden';
>     frame.onload = () => {
>       // The theme may have changed while this page was loading.
>       sendTheme(frame);
>       setTimeout(() => { frame.style.visibility = 'visible'; }, 100);
>     };
>     frame.contentWindow.location.replace(target.href);
>   }
>
>   document.querySelector('a[target="page1"]')?.addEventListener('click', event => {
>     event.preventDefault();
>     navigateFrame(getIframe('page1'), event.currentTarget.href);
>   });
>
> '''+s[b:]
> a=s.index('    // reduce white flash')
> b=s.index('    if (twoPageMode) {\n      // Compute',a)
> s=s[:a]+s[b:]
> s=s.replace('frame.src = pageUrl(index);','navigateFrame(frame, pageUrl(index));').replace('page1.src = pageUrl(currentPage - 1);',"navigateFrame(page1, pageUrl(currentPage - 1));").replace('event.data.href === frame.src','event.data.path === frame.dataset.path')
> p.write_text(s)
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text().replace('''  }
>   scheme.addEventListener("change", () => selectImages());''','''  } else {
>     window.addEventListener("message", event => {
>       if (event.source !== window.parent || event.data?.type !== "reader-theme") return;
>       const next = event.data.theme;
>       if (next === theme || !["l", "d", "o"].includes(next)) return;
>       theme = next;
>       replaceQuery(stateQuery(null, theme, params.has("s")));
>       selectImages();
>     });
>   }
>   scheme.addEventListener("change", () => selectImages());''').replace('type: "spread-height", href: location.href','type: "spread-height", path: location.pathname')
> p.write_text(s)
> PY
> bash /tmp/genfx -o /tmp/fxl/xhtml; bash /tmp/genfx --text-format svg; cat /tmp/testurls.py; git diff --check`
>
> - Ran `python - <<'PY'
> from pathlib import Path
> s=Path('/tmp/testurls.py').read_text().replace("   p.goto(reader+'?2&h')","""   previous=base+'t/fulltext.xhtml'
>    p.goto(previous)
>    p.goto(reader+'?2&h')
>    length=p.evaluate('history.length')""").replace("   p.frames[1].locator('body, svg').first.press('l')","""   f=p.frames[1]
>    f.evaluate('window.savedDocument=document')
>    f.evaluate('window.scrollTo(0,200)')
>    measure='[scrollY,document.querySelector("[data-images]").getBoundingClientRect().width]'
>    before=f.evaluate(measure)
>    f.locator('body, svg').first.press('l')""").replace("   p.reload()","""   assert f.evaluate('window.savedDocument===document')
>    assert f.evaluate(measure)==before,(before,f.evaluate(measure))
>    assert p.evaluate('history.length')==length""").replace("   p.locator('text=Print View').click()","""   assert p.evaluate('history.length')==length,(length,p.evaluate('history.length'))
>    p.go_back()
>    assert p.url==previous,p.url
>    print('back and scale passed',before,flush=True)
>    p.goto(reader)
>    p.locator('text=Print View').click()""")
> Path('/tmp/testback.py').write_text(s)
> PY
> $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py`
>
> - Ran `$(cat /tmp/pwpy) /tmp/testback.py`
>
> </details>
</details>

Fixed both issues.

- **Theme switching:** Pressing `L` now swaps only the image, preserving fit-to-width scaling and scroll position without reloading the iframe.
- **Browser history:** Page navigation, theme changes, and spread toggles no longer create history entries. Pressing Back leaves the EPUB reader.

Verified both fixes in Chromium over `file:` and HTTP, with XHTML and SVG pages.

> ok, i found another "bug" i want fixed:
>
> the color themes "light mode" and "dark mode" should be based on the average lightness of each original page image:if the original page image already is dark, then in darkmode we keep its colors, and in lightmode we invert its colors.
>
> exceptions from this rule:
>
> - if a page image has a "light mode" variant, then always use that in our "light mode" theme

> ok, i found another "bug" i want fixed:
>
> the color themes "light mode" and "dark mode" should be based on the average lightness of each original page image:
>
> - if the original page image is dark, then we keep its colors in darkmode, and we invert its colors in lightmode
> - if the original page image is light, then we keep its colors in lightmode, and we invert its colors in darkmode
>
> the lightness threshold (by default 50%) should be configurable via a CLI option
>
> exceptions from this rule:
>
> - if the original page image is dark, and it has a "light mode" variant, then always use that "light mode" variant in our "light mode" theme
> - if the original page image is light, and it has a "dark mode" variant, then always use that "dark mode" variant in our "dark mode" theme
>
> (i am not sure whether we should keep the extra complexity of "high contrast" variants, since they are rather trivial to generate from all the existing data, basically by converting all gray or colored text to black text (in light mode)... not sure, but lets keep it for now\...)

<details><summary>8 previous messages</summary>

> I’ll measure each original scan before compression and use that result when choosing whether to invert it. I’ll keep high-contrast variants and test both light and dark originals with partial variant sets.
>
> <details><summary>Explored 2 files, a search, ran 2 commands</summary>
>
> <details><summary>Explored 2 files, a search</summary>
>
> - Searched for `image_attributes|image_paths|for key, \(.*mode|marker|parse_args|from PIL` in `hocr-to-epub-fxl`
> - Read `./tests/test_hocr_to_epub_fxl.py`
> - Read `/tmp/hpy`
>
> </details>
>
> - Ran `sed -n '371,431p;587,604p;780,795p;942,955p;3475,3488p' bin/hocr-to-epub-fxl; git status --short -- bin/hocr-to-epub-fxl tests/test_hocr_to_epub_fxl.py`
>
> - Ran `python - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text().replace('from PIL import ImageFilter','from PIL import ImageFilter, ImageStat')
> s=s.replace('def compress_page_image(page_image_path, page_mode, args):','''def original_theme(image, threshold):
>     """Classify the full scan before scaling, color adjustment or binarization."""
>     gray = image if image.mode in ("1", "L") else image.convert("L")
>     lightness = ImageStat.Stat(gray).mean[0] * 100 / 255
>     return "dark" if lightness < threshold else "light"
>
>
> def compress_page_image(page_image_path, page_mode, args, *, original):
>     theme = None''')
> s=s.replace('        # read cache\n        with open(cached_page_image_path', '''        # Cached pixels may have been binarized or color-adjusted.
>         if original:
>             with Image.open(page_image_path) as source:
>                 theme = original_theme(source, args.lightness_threshold)
>         with open(cached_page_image_path''')
> s=s.replace('        im = Image.open(page_image_path)\n','''        im = Image.open(page_image_path)
>         if original:
>             theme = original_theme(im, args.lightness_threshold)
> ''')
> s=s.replace('    return img_data, page_w, page_h','    return img_data, page_w, page_h, theme')
> s=s.replace('        data, width, height = compress_page_image(source, mode, args)\n        if key == "original":','''        data, width, height, theme = compress_page_image(source, mode, args, original=key == "original")
>         if key == "original":
>             page_theme = theme''')
> s=s.replace('            image_paths,\n            args,','            image_paths,\n            page_theme,\n            args,').replace('        image_paths,\n        args,','        image_paths,\n        page_theme,\n        args,')
> s=s.replace('def image_attributes(paths, attr):','def image_attributes(paths, page_theme, attr):').replace('image_attributes(image_paths, "', 'image_attributes(image_paths, page_theme, "').replace('return fallback + f\'data-images=', 'return fallback + f\'data-original-theme="{page_theme}" data-images=')
> a=s.index('        const exact = high')
> b=s.index('      }\n      image.style.filter',a)
> s=s[:a]+'''        if (high && paths[mode + "-high"]) {
>           path = paths[mode + "-high"];
>         } else if (high && paths[opposite + "-high"]) {
>           path = paths[opposite + "-high"];
>           invert = true;
>         } else if (mode !== image.dataset.originalTheme) {
>           path = paths[mode] || paths.original;
>           invert = !paths[mode];
>         }
> '''+s[b:]
> s=s.replace('    for marker in ("light-mode",', '''    parser.add_argument(
>         "--lightness-threshold", type=float, default=50, metavar="PERCENT",
>         help="classify original pages below this mean grayscale percentage as dark (0-100, default: 50)",
>     )
>     for marker in ("light-mode",''')
> s=s.replace('    args = parser.parse_args()','''    args = parser.parse_args()
>     if not 0 <= args.lightness_threshold <= 100:
>         parser.error("--lightness-threshold must be between 0 and 100")''')
> p.write_text(s)
> PY
> $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py; grep -n 'page_theme\|original_theme' bin/hocr-to-epub-fxl; $(cat /tmp/hpy) - <<'PY'
> from PIL import Image,ImageStat
> for v in [0,1,255]:
>  print(ImageStat.Stat(Image.new("1",(5,5),v)).mean)
> PY`
>
> </details>
>
> > I’ll measure each original scan before compression
>
> probably we should store the average lighness values somewhere in the generated EPUB file, mabye in index.xhtml
>
> I’ll store the measured percentage on each page image and add a page-ordered list to `index.xhtml`. That will make the values easy to inspect and keep standalone pages independent of the reader.
>
> <details><summary>Explored 2 files, a search, ran 2 commands</summary>
>
> <details><summary>Explored 2 files, a search</summary>
>
> - Searched for `svg_path, svg_data|svg_path_list =|svg_path_list.append|READER_QUERY_JS|original_theme|lightness` in `hocr-to-epub-fxl`
> - Read `./bin/hocr-to-epub-fxl`
> - Read `/tmp/fxl/1.hocr`
>
> </details>
>
> - Ran `head -50 bin/hocr-to-epub-fxl; sed -n '342,350p;541,548p;562,571p' bin/hocr-to-epub-fxl`
>
> - Ran `python - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> a=s.index('# TODO store the lightness')
> s=s[:a]+s[s.index('# TODO fit width',a):]
> s=s.replace('def original_theme(image, threshold):','def average_lightness(image):').replace('"""Classify the full scan before scaling, color adjustment or binarization."""','"""Mean grayscale percentage before scaling, color adjustment or binarization."""').replace('gray = image if image.mode in ("1", "L") else image.convert("L")','gray = image if image.mode == "L" else image.convert("L")').replace('    lightness = ImageStat.Stat(gray).mean[0] * 100 / 255\n    return "dark" if lightness < threshold else "light"','    return ImageStat.Stat(gray).mean[0] * 100 / 255')
> s=s.replace('    theme = None','    lightness = None').replace('theme = original_theme(source, args.lightness_threshold)','lightness = average_lightness(source)').replace('theme = original_theme(im, args.lightness_threshold)','lightness = average_lightness(im)').replace('return img_data, page_w, page_h, theme','return img_data, page_w, page_h, lightness').replace('data, width, height, theme = compress_page_image','data, width, height, lightness = compress_page_image').replace('page_theme = theme','page_lightness = lightness').replace('page_theme','page_lightness')
> s=s.replace('def image_attributes(paths, page_lightness, attr):','def image_attributes(paths, page_lightness, threshold, attr):\n    theme = "dark" if page_lightness < threshold else "light"').replace('data-original-theme="{page_lightness}"','data-lightness="{page_lightness}" data-original-theme="{theme}"').replace('image_attributes(image_paths, page_lightness, "', 'image_attributes(image_paths, page_lightness, args.lightness_threshold, "')
> s=s.replace('return svg_path, svg_data, compressed','return svg_path, svg_data, compressed, page_lightness').replace('svg_path, svg_data, compressed = page_result','svg_path, svg_data, compressed, lightness = page_result\n            lightness_values.append(lightness)').replace('        svg_path_list = []','        lightness_values = []\n        svg_path_list = []')
> s=s.replace('        reader_html_data = reader_html_data.replace(b"/* READER_QUERY_JS */"', '''        # Percentages follow the reader's page order. Appended documents have no scan.
>         lightness_info = {
>             "threshold": args.lightness_threshold,
>             "pages": lightness_values + [None] * len(appended_page_path_list),
>         }
>         reader_html_data = reader_html_data.replace(
>             b'{"pages":[]}', json.dumps(lightness_info).encode("ascii"), 1
>         )
>         reader_html_data = reader_html_data.replace(b"/* READER_QUERY_JS */"''')
> p.write_text(s)
> p=Path('hocr/data/svg-ebook-reader.html')
> s=p.read_text().replace('<script>\n  // <![CDATA[','<script type="application/json" id="page-lightness">{"pages":[]}</script>\n<script>\n  // <![CDATA[')
> p.write_text(s)
> PY
> grep -n 'page-lightness' hocr/data/svg-ebook-reader.html; $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py; git diff --check`
>
> </details>
>
> probably also each page HTML file should know the average lightness of its page image
>
> Each generated XHTML and SVG page now carries its own `data-lightness` percentage and `data-original-theme`. I’ll check that these agree with `index.xhtml` after a cached rebuild with a different threshold.
>
> <details><summary>Ran 2 commands</summary>
>
> - Ran `cat >>tests/test_hocr_to_epub_fxl.py <<'PY'
>
>     def test_original_lightness_and_cached_threshold_change(self):
>         root = Path(__file__).resolve().parents[1]
>         with tempfile.TemporaryDirectory() as directory:
>             folder = Path(directory)
>             pages = []
>             for n, value in enumerate((0, 102, 255), 1):
>                 page = folder / f'{n}.hocr'
>                 pages.append(page)
>                 page.write_text(f"""<html><body>
> <div class='ocr_page' id='page_1' title='image "{n}.tiff"; bbox 0 0 80 120; ppageno 0; scan_res 600 600'></div>
> </body></html>""")
>                 Image.new('L', (80, 120), value).save(folder / f'{n}.tiff')
>             book = folder / 'test.epub'
>             for fmt, options, threshold in [('xhtml', [], 50), ('svg', ['--lightness-threshold', '40'], 40)]:
>                 subprocess.run([
>                     sys.executable, 'bin/hocr-to-epub-fxl', '--jobs', '1',
>                     '--doc-title', 'Test', '--doc-identifier', 'test',
>                     '--doc-modified', '2025-01-01T00:00:00Z',
>                     '--image-format', 'png', '--text-format', fmt,
>                     '--image-color-levels', '45x100', *options, '-o', book, *pages,
>                 ], cwd=root, check=True)
>                 with zipfile.ZipFile(book) as epub:
>                     reader = ET.fromstring(epub.read('index.xhtml'))
>                     info = json.loads(reader.find(".//*[@id='page-lightness']").text)
>                     self.assertEqual(info, {'threshold': threshold, 'pages': [0, 40, 100]})
>                     for n, value in enumerate(info['pages'], 1):
>                         doc = ET.fromstring(epub.read(f'w/{n}.{fmt}'))
>                         image = doc.find('.//*[@data-images]')
>                         self.assertEqual(float(image.get('data-lightness')), value)
>                         self.assertEqual(image.get('data-original-theme'),
>                                          'dark' if value < threshold else 'light')
> PY
> $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py 2>&1 | tail -22
> mkdir -p /tmp/lightfx
> $(cat /tmp/hpy) - <<'PY'
> from PIL import Image
> from pathlib import Path
> for n in range(1,5):
>  Path(f'/tmp/lightfx/{n}.hocr').write_text(Path('/tmp/fxl/1.hocr').read_text().replace('1.tiff',f'{n}.tiff'))
>  Image.new('RGB',(100,150),'black' if n%2 else 'white').save(f'/tmp/lightfx/{n}.tiff')
>  if n>2:
>   for suffix in ('light-mode','dark-mode','light-mode.high-contrast'):
>    Image.new('RGB',(100,150),'gray').save(f'/tmp/lightfx/{n}.{suffix}.tiff')
> PY
> sed 's@/tmp/fxl/@/tmp/lightfx/@g' /tmp/genfx >/tmp/genlight
> bash /tmp/genlight; grep page-lightness /tmp/lightfx/book/index.xhtml`
> - Ran `cat >/tmp/checklight.py <<'PY'
> from playwright.sync_api import sync_playwright
> import shutil
> with sync_playwright() as pw:
>  b=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--no-sandbox'])
>  p=b.new_page()
>  for query,expected in [('l',['!1.webp','2.webp','3.light-mode.webp','4.webp']),('d',['1.webp','!2.webp','3.webp','4.dark-mode.webp']),('o',['1.webp','2.webp','3.webp','4.webp']),('l&h',['!1.webp','2.webp','3.light-mode.high-contrast.png','4.light-mode.high-contrast.png']),('d&h',['1.webp','!2.webp','!3.light-mode.high-contrast.png','!4.light-mode.high-contrast.png'])]:
>   p.goto('file:///tmp/lightfx/book/x/allpages.xhtml?'+query)
>   actual=p.locator('[data-images]').evaluate_all('imgs=>imgs.map(i=>(i.style.filter.includes("invert")?"!":"")+i.src.split("/").pop())')
>   print(query,actual)
>   assert actual==expected
> PY
> $(cat /tmp/pwpy) /tmp/checklight.py`
>
> </details>
</details>

Implemented automatic per-page lightness detection.

- Original images matching the selected theme retain their colors.
- Opposite-theme images use the corresponding variant when available, otherwise they are inverted.
- Original mode and high-contrast variants remain supported.

The new CLI option defaults to 50%:

```sh
--lightness-threshold 50
```

Lightness is measured before compression, scaling, and color adjustments.

**Stored metadata**

Each page image in XHTML and SVG now includes attributes such as:

```html
data-lightness="23.7" data-original-theme="dark"
```

`index.xhtml` also stores the threshold and all page lightness percentages in page order as JSON.

Verified with mixed light and dark pages, missing variants, high-contrast variants, and cached rebuilds with changed thresholds. All tests passed.

> nice.
>
> but i noticed that my idea "lightness threshold with default 50%" is too simple: page images (without "light" or "dark" variants) with an average lightness close to 50% (lets say between 40% and 60%) should always be displayed in their original colors, because they are "dark enough for dark mode" and "light enough for light mode", and inverting their colors would unnecessarily distort the original colors. but if such near-50%-lightness page images have variants, then these variants should be preferred for our "light mode" and "dark mode". so actually we need two thresholds, and setting only one threshold should make the other threshold symmetric around 50% (the average of both thresholds should be 50% by default), so for example when i set the lower threshold to 45% then the upper threshold should default to 55%
>
> we already have this: if a page image has a variant (either "light" or "dark"), then that variant should be used for the corresponding color theme: use the light variant in light mode, and use the dark variant in dark mode. simple. i want to change this: if the corresponding image variant does not exist, but the opposite variant does exist, then use the opposite variant and invert its colors (CSS style: `filter: invert() hue-rotate(180deg)`). rationale: some pages can have a mixed color theme, for example the upper half is dark and the lower half is light and the average lightness is 50%. to "fix" this color theme, i want to store only one extra image, for example the "light-mode" variant of that page, and that variant should be used both in our "light mode" and in our "dark mode" (with inverted colors), and only our "original mode" should show the original page image (with its mixed color theme)

<details><summary>4 previous messages</summary>

> I’ll make supplied variants take priority in both themes and use the 40–60% neutral range only when no regular variant is available. I’ll also test mirrored thresholds and pages with just one variant.
>
> <details><summary>Ran 3 commands</summary>
>
> - Ran `grep -nE 'lightness.threshold|threshold"|originalTheme|image_attributes|paths\[mode|data-original-theme' bin/hocr-to-epub-fxl tests/test_hocr_to_epub_fxl.py; sed -n '625,637p;685,710p;2888,2905p;3498,3511p' bin/hocr-to-epub-fxl; tail -38 tests/test_hocr_to_epub_fxl.py; cat /tmp/genlight`
> - Ran `python - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text().replace('def image_attributes(paths, page_lightness, threshold, attr):\n    theme = "dark" if page_lightness < threshold else "light"', '''def image_attributes(paths, page_lightness, args, attr):
>     if page_lightness < args.lightness_threshold_lower:
>         theme = "dark"
>     elif page_lightness > args.lightness_threshold_upper:
>         theme = "light"
>     else:
>         theme = "neutral"''').replace('image_paths, page_lightness, args.lightness_threshold,','image_paths, page_lightness, args,')
> s=s.replace('''        } else if (mode !== image.dataset.originalTheme) {
>           path = paths[mode] || paths.original;
>           invert = !paths[mode];''','''        } else if (paths[mode]) {
>           path = paths[mode];
>         } else if (paths[opposite]) {
>           path = paths[opposite];
>           invert = true;
>         } else {
>           invert = image.dataset.originalTheme === opposite;''')
> s=s.replace('            "threshold": args.lightness_threshold,','''            "lower": args.lightness_threshold_lower,
>             "upper": args.lightness_threshold_upper,''')
> s=s.replace('''        "--lightness-threshold", type=float, default=50, metavar="PERCENT",
>         help="classify original pages below this mean grayscale percentage as dark (0-100, default: 50)",''','''        "--lightness-threshold-lower", type=float, metavar="PERCENT",
>         help="pages below this lightness are dark (default: 40, or 100 minus the upper threshold)",
>     )
>     parser.add_argument(
>         "--lightness-threshold-upper", type=float, metavar="PERCENT",
>         help="pages above this lightness are light (default: 60, or 100 minus the lower threshold)",
>     )
>     parser.add_argument(
>         "--lightness-threshold", type=float, metavar="PERCENT",
>         help="set either edge of a neutral range symmetric around 50 percent",''')
> s=s.replace('''    if not 0 <= args.lightness_threshold <= 100:
>         parser.error("--lightness-threshold must be between 0 and 100")''','''    lower, upper = args.lightness_threshold_lower, args.lightness_threshold_upper
>     if args.lightness_threshold is not None:
>         if lower is not None or upper is not None:
>             parser.error("--lightness-threshold cannot be combined with explicit lower or upper thresholds")
>         lower, upper = sorted((args.lightness_threshold, 100 - args.lightness_threshold))
>     if lower is None:
>         lower = 40 if upper is None else 100 - upper
>     if upper is None:
>         upper = 100 - lower
>     if not 0 <= lower <= upper <= 100:
>         parser.error("lightness thresholds must satisfy 0 <= lower <= upper <= 100")
>     args.lightness_threshold_lower = lower
>     args.lightness_threshold_upper = upper''')
> p.write_text(s)
> p=Path('tests/test_hocr_to_epub_fxl.py')
> s=p.read_text().replace('(0, 102, 255)', '(0, 102, 153, 255)').replace("""            for fmt, options, threshold in [('xhtml', [], 50), ('svg', ['--lightness-threshold', '40'], 40)]:""","""            for fmt, options, lower, upper in [
>                 ('xhtml', [], 40, 60),
>                 ('svg', ['--lightness-threshold-lower', '45'], 45, 55),
>                 ('xhtml', ['--lightness-threshold-upper', '65'], 35, 65),
>                 ('svg', ['--lightness-threshold-lower', '35', '--lightness-threshold-upper', '55'], 35, 55),
>                 ('xhtml', ['--lightness-threshold', '42'], 42, 58),
>             ]:""").replace("{'threshold': threshold, 'pages': [0, 40, 100]}","{'lower': lower, 'upper': upper, 'pages': [0, 40, 60, 100]}").replace("'dark' if value < threshold else 'light'","'dark' if value < lower else 'light' if value > upper else 'neutral'")
> p.write_text(s)
> PY
> $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py 2>&1 | tail -8; git diff --check; ls /tmp/lightfx | head`
> - Ran `$(cat /tmp/hpy) - <<'PY'
> from PIL import Image
> from pathlib import Path
> for n in (5,6,7):
>  Path(f'/tmp/lightfx/{n}.hocr').write_text(Path('/tmp/lightfx/1.hocr').read_text().replace('1.tiff',f'{n}.tiff'))
>  im=Image.new('L',(100,150),0)
>  im.paste(255,(0,75,100,150))
>  im.save(f'/tmp/lightfx/{n}.tiff')
>  if n>5:
>   marker='light-mode' if n==6 else 'dark-mode'
>   im.save(f'/tmp/lightfx/{n}.{marker}.tiff')
> PY
> bash /tmp/genlight
> sed '/ for query/,$d' /tmp/checklight.py >/tmp/checkneutral.py
> cat >>/tmp/checkneutral.py <<'PY'
>  for query,expected in [
>   ('l',['!1','2','3.light-mode','4.light-mode','5','6.light-mode','!7.dark-mode']),
>   ('d',['1','!2','3.dark-mode','4.dark-mode','5','!6.light-mode','7.dark-mode']),
>   ('o',list('1234567')),
>   ('d&h',['1','!2','!3.light-mode.high-contrast','!4.light-mode.high-contrast','5','!6.light-mode','7.dark-mode'])]:
>   p.goto('file:///tmp/lightfx/book/x/allpages.xhtml?'+query)
>   actual=p.locator('[data-images]').evaluate_all('imgs=>imgs.map(i=>(i.style.filter.includes("invert")?"!":"")+i.src.split("/").pop().split(".").slice(0,-1).join("."))')
>   print(query,actual)
>   assert actual==expected
> PY
> cat /tmp/checkneutral.py | head -6; grep page-lightness /tmp/lightfx/book/index.xhtml`
>
> </details>
>
> The generator tests passed for both boundaries, mirrored thresholds, and an asymmetric range. I’ll now check three half-black, half-white pages in Chromium, one with no variant, one with only a light variant, and one with only a dark variant.
>
> <details><summary>Ran a command</summary>
>
> - Ran `$(cat /tmp/pwpy) /tmp/checkneutral.py`
>
> </details>
</details>

Implemented both changes.

**Variant selection now takes priority:**

1. Use the matching theme variant if available.
2. Otherwise, use the opposite variant with `invert() hue-rotate(180deg)`.
3. Otherwise, use the original image according to its average lightness.

| Original lightness | Light mode | Dark mode |
|---|---|---|
| Below 40% | Inverted | Original |
| 40–60% inclusive | Original | Original |
| Above 60% | Original | Inverted |

**New CLI options**

```sh
--lightness-threshold-lower 45
--lightness-threshold-upper 55
```

Specifying either threshold automatically mirrors the other around 50%. Explicitly specifying both allows asymmetric ranges.

Original mode and high-contrast variants remain supported.

Verified with generator tests and Chromium, including mixed-color pages with exactly one variant. All checks passed.

> > Otherwise, use the opposite variant with invert() hue-rotate(180deg).
>
> that was a bad design choice on my part, because when the original page image is dark and it contains photographs, then the original page image looks better than the inverted lightmode variant, because `hue-rotate(180deg)` does not fully "uninvert colors". so this approach would only work if `hue-rotate(180deg)` would "uninvert colors".
>
> so please revert that change
>
> Response annotation
>
> > Otherwise, use the opposite variant with invert() hue-rotate(180deg).

<details><summary>2 previous messages</summary>

> I’ll remove the opposite-variant fallback and keep the neutral range and matching-variant priority. I’ll check that a dark original with only a light variant stays untouched in dark mode.
>
> <details><summary>Edited a file, explored 3 files, ran 2 commands</summary>
>
> <details><summary>Explored 3 files</summary>
>
> - Read `./bin/hocr-to-epub-fxl`
> - Read `/tmp/checkneutral.py`
> - Read `/tmp/genlight`
>
> </details>
>
> - Wrote `./bin/hocr-to-epub-fxl` (+0 -3)
>
> - Ran `$(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py 2>&1 | tail -4; git diff --check; cd /tmp/lightfx; cp 1.tiff 8.tiff; cp 2.tiff 8.light-mode.tiff; sed 's/1.tiff/8.tiff/' 1.hocr >8.hocr; cd - >/dev/null; bash /tmp/genlight; sed -e 's/!7.dark-mode/7/g;s/!6.light-mode/6/g;s/1234567/12345678/g;s/\x277\x27\]/\x277\x27,\x278.light-mode\x27]/g;s/\x277.dark-mode\x27\]/\x277.dark-mode\x27,\x278\x27]/g' /tmp/checkneutral.py >/tmp/checkrevert.py; tail -9 /tmp/checkrevert.py`
>
> - Ran `$(cat /tmp/pwpy) /tmp/checkrevert.py`
>
> </details>
</details>

Reverted the opposite-variant fallback for normal contrast. :codex-annotation{index="1" id="b373a3ce-231c-4e72-84d3-3a9238f1c8e5"}

The reader now uses the matching variant when available. Otherwise, it uses the original image with the existing lightness thresholds.

The 40–60% neutral range and high-contrast behavior remain unchanged.

All generator and Chromium checks passed.

> for the "opposite-variant fallback", i have found a better solution, by replacing the CSS filter `invert() hue-rotate(180deg)` with `invert() grayscale()` (or `grayscale() invert()`, i guess both filter chains have the same performance...). this is better, because no colors (grayscale) are better than wrong colors (`invert() hue-rotate(180deg)`). also, in dark mode, my human eyes prefer low-saturation colors (or no colors at all) (aka "high contrast"), see also docs/chat/ChatGPT-Nighttime-Color-Vision-20270101-2048.md
>
> so the decision tree should look something like this:
>
> - original page image is light + reader is in light mode = show the original image
> - original page image is light + reader is in dark mode = show the original image with `filter: invert() grayscale()`
> - original page image is light + reader is in dark mode + there is a dark-mode variant of the page image = show the dark-mode variant of the page image
> - original page image is dark + reader is in light mode + there is a light-mode variant of the page image = show the light-mode variant of the page image
> - original page image is light + reader is in dark mode + there is a light-mode variant of the page image = show the dark-mode variant of the page image with `filter: invert() grayscale()`
> - reader is in original mode = show the original image (but still allow fine-tuning of colors via the `contrast` and `grayscale` parameters, see below)
>
> in high-contrast mode (toggle: hotkey "C", valueless query parameter "c"), if no "high-contrast" variant image exists, then the original page image should be transformed with the CSS filter `grayscale(1) contrast(2)` (to remove colors and increase the contrast from darkgray to black and from lightgray to white). this works for simple page images (plain colors, no photographs), so i dont have to waste disk space for the variant images.
>
> in future versions, i want to expose the grayscale and contrast parameters to the GUI, so the user can change the default `grayscale(1)` filter to something like `grayscale(0.5)` or `grayscale(0.8)`, and so the user can change the default `contrast(2)` filter to something like `contrast(1.5)` or `contrast(4)`. these custom grayscale and contrast values should be stored as a query parameter like `g=0.5` and `c=1.5` (for contrast, the noop filter is `contrast(1)`, and values below 1 make no sense) (for grayscale, only values between 0 and 1 make sense). currently this should be supported by setting these values via query string parameters ("headless" interface, no GUI controls for now)

<details><summary>6 previous messages</summary>

> I’ll check the current image-selection and URL code, then add `C`, `c`, `c=…`, and `g=…` to the reader and standalone pages. I’m interpreting the light-only example as using the available light variant with grayscale inversion when no dark variant exists.
>
> <details><summary>Ran 3 commands</summary>
>
> - Ran `sed -n '636,789p' bin/hocr-to-epub-fxl; grep -nE 'stateQuery|theme|Theme|shiftKey|Print View|turnPage|reader-' hocr/data/svg-ebook-reader.html; grep -nE 'contrast|grayscale|hue-rotate|stateQuery' bin/hocr-to-epub-fxl | head -32; head -15 docs/chat/ChatGPT-Nighttime-Color-Vision-20270101-2048.md; cat /tmp/genlight`
> - Ran `sed -n '289,308p' hocr/data/svg-ebook-reader.html; grep -nE 'lightness|threshold|allpages.xhtml\?' bin/hocr-to-epub-fxl | tail -22; tail -37 tests/test_hocr_to_epub_fxl.py; git status --short -- bin/hocr-to-epub-fxl hocr/data/svg-ebook-reader.html tests/test_hocr_to_epub_fxl.py; ls /tmp/lightfx/*.hocr`
> - Ran `sed -n '695,723p' bin/hocr-to-epub-fxl; grep -nE 'allpages.xhtml|hue-rotate|grayscale\(' bin/hocr-to-epub-fxl | head -22; cat /tmp/hpy /tmp/pwpy`
>
> </details>
>
> I’ll keep `h` working for old bookmarks and write `c` in new URLs. Bare `c` will prefer a supplied high-contrast image. Explicit filter values will use CSS so a preprocessed image doesn’t override the requested settings.
>
> <details><summary>Ran 2 commands</summary>
>
> - Ran `cat >/tmp/contrastedit.py <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text().replace('  const highContrast = params.has("h") || params.get("contrast") === "high";','''  function numericParam(key, min, max) {
>     const raw = params.get(key);
>     if (!raw?.trim()) return null;
>     const value = Number(raw);
>     return Number.isFinite(value) && value >= min && value <= max ? value : null;
>   }
>
>   const grayscale = numericParam("g", 0, 1);
>   const customContrast = numericParam("c", 1, Infinity);
>   // A bare c prefers precomputed variants. Numeric values request CSS filters.
>   const preset = params.get("c") === "" || params.has("h") || params.get("contrast") === "high";
>   let contrast = customContrast ?? (preset ? "auto" : null);
>
>   function toggleContrast() {
>     contrast = contrast > 1 || contrast === "auto" ? null : (customContrast > 1 ? customContrast : "auto");
>   }''')
> s=s.replace('    const flags = [page, mode, highContrast && "h", spread && "s"].filter(Boolean);','''    const c = contrast === "auto" ? "c" : contrast !== null && "c=" + contrast;
>     const flags = [page, mode, c, grayscale !== null && "g=" + grayscale, spread && "s"].filter(Boolean);''')
> s=s.replace('    const high = printing || highContrast;', '''    const high = printing || contrast === "auto" || contrast > 1;
>     const usePreset = high && grayscale === null && (contrast === "auto" || contrast === null);''')
> a=s.index('      let path = paths.original;')
> b=s.index('      const attr = image.localName',a)
> s=s[:a]+'''      let path = paths.original;
>       let invert = false;
>       let applyContrast = high;
>       if (mode !== "original") {
>         const suffix = high ? "-high" : "";
>         const matching = paths[mode + suffix];
>         const reverse = paths[opposite + suffix];
>         if ((!high || usePreset) && (matching || reverse)) {
>           path = matching || reverse;
>           invert = !matching;
>           applyContrast = false;
>         } else {
>           invert = image.dataset.originalTheme === opposite;
>         }
>       }
>       const filters = [];
>       if (invert) filters.push("invert()");
>       const gray = grayscale ?? (invert || applyContrast ? 1 : 0);
>       if (gray) filters.push("grayscale(" + gray + ")");
>       if (applyContrast) filters.push("contrast(" + (contrast > 1 ? contrast : 2) + ")");
>       image.style.filter = filters.join(" ") || "none";
> '''+s[b:]
> s=s.replace('      if (event.key.toLowerCase() !== "l" || event.defaultPrevented ||','''      const key = event.key.toLowerCase();
>       if (!["l", "c"].includes(key) || event.repeat || event.defaultPrevented ||''').replace('      cycleTheme();\n      replaceQuery','      if (key === "l") cycleTheme();\n      else toggleContrast();\n      replaceQuery')
> s=s.replace('''      const next = event.data.theme;
>       if (next === theme || !["l", "d", "o"].includes(next)) return;
>       theme = next;''','''      const {theme: next, contrast: value} = event.data;
>       if (!["l", "d", "o"].includes(next)) return;
>       if (value !== null && value !== "auto" && !(Number.isFinite(value) && value >= 1)) return;
>       if (next === theme && value === contrast) return;
>       theme = next;
>       contrast = value;''')
> s=s.replace('"e", "d", "l"].includes(key)', '"e", "d", "l", "c"].includes(key)').replace('    if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || (event.shiftKey && key !== "l")) return;', '''    const toggle = key === "l" || key === "c";
>     if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey ||
>         (event.shiftKey && !toggle) || (event.repeat && toggle)) return;''')
> p.write_text(s)
> p=Path('hocr/data/svg-ebook-reader.html')
> s=p.read_text().replace('allpages.xhtml?l&amp;h','allpages.xhtml?l&amp;c').replace("theme: theme || systemTheme()}","theme: theme || systemTheme(), contrast}").replace("    else if (key === 'l') {\n      cycleTheme();","    else if (key === 'l' || key === 'c') {\n      if (key === 'l') cycleTheme();\n      else toggleContrast();")
> s=s.replace('''    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || (e.shiftKey && e.key !== "L")) return;
>     if (e.target.isContentEditable || e.target.closest('input, textarea, select')) return;
>     const key = e.key.toLowerCase();''','''    const key = e.key.toLowerCase();
>     const toggle = key === 'l' || key === 'c';
>     if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey ||
>         (e.shiftKey && !toggle) || (e.repeat && toggle)) return;
>     if (e.target.isContentEditable || e.target.closest('input, textarea, select')) return;''')
> p.write_text(s)
> p=Path('tests/test_hocr_to_epub_fxl.py')
> p.write_text(p.read_text().replace('allpages.xhtml?l&h','allpages.xhtml?l&c'))
> PY
> python /tmp/contrastedit.py; git diff --check; bash /tmp/genlight; bash /tmp/genlight --text-format svg -o /tmp/lightfx/svg; $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py 2>&1 | tail -10; grep -n 'contrast\|toggle' hocr/data/svg-ebook-reader.html | tail -12`
> - Ran `grep -n 'contrast\|toggle' hocr/data/svg-ebook-reader.html | tail -12; git diff --stat; $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py 2>&1 | tail -12; grep -n 'reader-theme\|const preset' /tmp/lightfx/book/index.xhtml`
>
> </details>
>
> The generator tests pass. I’ll now check the rendered filters and image URLs in Chromium, including `C` from inside an iframe, custom settings in original mode, and whether toggling preserves the fitted page and browser history.
>
> <details><summary>Ran 3 commands</summary>
>
> - Ran `cat >/tmp/checkcontrast.py <<'PY'
> from playwright.sync_api import sync_playwright
> import shutil
> with sync_playwright() as pw:
>  b=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--no-sandbox'])
>  for folder,ext in [('book','xhtml'),('svg','svg')]:
>   p=b.new_page(color_scheme='dark')
>   errors=[]
>   p.on('pageerror',lambda e: errors.append(str(e)))
>   p.set_default_timeout(3000)
>   base='file:///tmp/lightfx/'+folder+'/'
>   def check(frame,name,filters):
>    frame.wait_for_function("""([name,filters])=>{
>     const i=document.querySelector('[data-images]');
>     return i && (i.getAttribute('src')||i.getAttribute('href')||'').endsWith('/'+name) && i.style.filter===filters
>    }""",arg=[name,filters])
>   for n,q,name,filters in [
>    (2,'d','2.webp','invert() grayscale(1)'),
>    (6,'d','6.light-mode.webp','invert() grayscale(1)'),
>    (7,'l','7.dark-mode.webp','invert() grayscale(1)'),
>    (3,'d','3.dark-mode.webp','none'),
>    (3,'l&c','3.light-mode.high-contrast.png','none'),
>    (3,'d&c','3.light-mode.high-contrast.png','invert() grayscale(1)'),
>    (2,'d&c','2.webp','invert() grayscale(1) contrast(2)'),
>    (3,'o&c=1.5&g=0.5','3.webp','grayscale(0.5) contrast(1.5)'),
>    (3,'o&g=0.8','3.webp','grayscale(0.8)'),
>    (3,'o&g=1.1&c=0.9','3.webp','none'),
>    (2,'d&g=0','2.webp','invert()'),
>    (3,'o&c','3.webp','grayscale(1) contrast(2)')]:
>    print(ext,n,q,flush=True)
>    p.goto(base+'w/'+str(n)+'.'+ext+'?'+q)
>    check(p.main_frame,name,filters)
>   p.keyboard.press('C')
>   check(p.main_frame,'3.webp','none')
>   p.goto(base+'index.xhtml?2&d&g=0.5&c=1.5&s')
>   f=p.frames[1]
>   check(f,'2.webp','invert() grayscale(0.5) contrast(1.5)')
>   f.evaluate('window.initialDocument=document')
>   length=p.evaluate('history.length')
>   f.locator('body, svg').first.press('c')
>   check(f,'2.webp','invert() grayscale(0.5)')
>   assert p.url.endswith('?2&d&g=0.5&s'),p.url
>   p.keyboard.press('C')
>   check(f,'2.webp','invert() grayscale(0.5) contrast(1.5)')
>   check(p.frames[2],'3.webp','grayscale(0.5) contrast(1.5)')
>   assert f.evaluate('window.initialDocument===document')
>   assert p.evaluate('history.length')==length
>   assert p.url.endswith('?2&d&c=1.5&g=0.5&s'),p.url
>   p.goto(base+'index.xhtml?3&l&h')
>   check(p.frames[1],'3.light-mode.high-contrast.png','none')
>   assert p.url.endswith('?3&l&c')
>   assert not errors,errors
>   p.close()
> PY
> grep -n 'filter =\|const grayscale' /tmp/lightfx/book/w/2.xhtml |cut -c1-120`
> - Ran `$(cat /tmp/pwpy) /tmp/checkcontrast.py`
> - Ran `git diff --check; git diff -- bin/hocr-to-epub-fxl | head -105`
>
> </details>
</details>

Implemented the new image-selection logic and contrast controls.

- Opposite-theme variants are used with `invert() grayscale(1)` when the matching variant is missing.
- **C** toggles high contrast, preferring existing high-contrast variants and otherwise applying `grayscale(1) contrast(2)` to the original.
- **L** continues cycling color themes.
- Original mode supports custom grayscale and contrast settings.

### URL parameters

| Example | Effect |
|---|---|
| `?123&d&c` | Dark mode, high contrast |
| `?123&d&g=0.8` | Dark mode, 80% grayscale |
| `?123&l&c=4` | Light mode, 4× contrast |
| `?123&o&g=0.5&c=1.5` | Original image, 50% grayscale, 1.5× contrast |

Grayscale accepts values from 0 to 1. Contrast accepts values of 1 or higher. Invalid values are ignored.

Existing `h` bookmarks remain supported. No GUI controls were added.

Verified in Chromium with XHTML and SVG pages, including standalone pages, spreads, hotkeys, and browser history. All tests passed.

> what i was trying to say with
>
> > in dark mode, my human eyes prefer low-saturation colors
>
> is that
>
> - the viewer in dark mode should enable high-contrast by default (so hitting "C" in darkmode disables high-contrast)
> - the viewer in light mode should disable high-contrast by default (so hitting "C" in lightmode enables high-contrast)
>
> a bug in the current version: if the viewer is in dark mode, and a light-mode variant exists, and the user enables high-contrast, then the viewer uses the original page image (with filters: invert + grayscale + contrast), but instead of the original page image it should use the light-mode variant. only in the "original color mode" it should use the original page image

<details><summary>2 previous messages</summary>

> I’ll make contrast follow the active theme by default and fix the fallback so high contrast uses the available light or dark variant before the original. I’ll also check that turning contrast off in dark mode survives navigation and reloads.
>
> <details><summary>Edited a file, ran 4 commands</summary>
>
> - Ran `sed -n '650,773p' bin/hocr-to-epub-fxl; grep -nE 'contrast|cycleTheme|systemTheme|stateQuery' hocr/data/svg-ebook-reader.html; cat /tmp/genlight; ls /tmp/lightfx/*.hocr`
> - Wrote `./bin/hocr-to-epub-fxl` (+24 -11)
> - Ran `bash /tmp/genlight; bash /tmp/genlight --text-format svg -o /tmp/lightfx/svg; git diff --check; $(cat /tmp/hpy) -m unittest discover -s tests -p test_hocr_to_epub_fxl.py 2>&1 | tail -5`
> - Ran `sed '/  for n,q,name,filters/,$d' /tmp/checkcontrast.py >/tmp/checkdefaults.py
> cat >>/tmp/checkdefaults.py <<'PY'
>   high='invert() grayscale(1) contrast(2)'
>   normal='invert() grayscale(1)'
>   p.goto(base+'index.xhtml?6')
>   check(p.frames[1],'6.light-mode.webp',high)
>   p.frames[1].locator('body, svg').first.press('c')
>   check(p.frames[1],'6.light-mode.webp',normal)
>   assert p.url.endswith('?6&c=1'),p.url
>   p.reload()
>   check(p.frames[1],'6.light-mode.webp',normal)
>   p.locator('#nextPage').click()
>   check(p.frames[1],'7.dark-mode.webp','none')
>   p.keyboard.press('C')
>   check(p.frames[1],'7.dark-mode.webp','grayscale(1) contrast(2)')
>   p.keyboard.press('l')
>   check(p.frames[1],'7.dark-mode.webp',normal)
>   p.keyboard.press('l')
>   check(p.frames[1],'7.webp','none')
>   p.goto(base+'index.xhtml?6')
>   p.emulate_media(color_scheme='light')
>   check(p.frames[1],'6.light-mode.webp','none')
>   p.keyboard.press('c')
>   check(p.frames[1],'6.light-mode.webp','grayscale(1) contrast(2)')
>   for n,q,name,filters in [
>    (6,'d&c','6.light-mode.webp',high),
>    (6,'d&c=1.5&g=0.5','6.light-mode.webp','invert() grayscale(0.5) contrast(1.5)'),
>    (3,'d','3.light-mode.high-contrast.png',normal),
>    (3,'l','3.light-mode.webp','none'),
>    (3,'o&c','3.webp','grayscale(1) contrast(2)'),
>    (8,'d','8.light-mode.webp',high)]:
>    p.goto(base+'w/'+str(n)+'.'+ext+'?'+q)
>    check(p.main_frame,name,filters)
>   p.keyboard.press('c')
>   check(p.main_frame,'8.light-mode.webp',normal)
>   assert not errors,errors
>   print(ext,'passed')
> PY
> head -16 /tmp/checkdefaults.py`
> - Ran `$(cat /tmp/pwpy) /tmp/checkdefaults.py`
>
> </details>
</details>

Fixed both issues.

- **Dark mode:** High contrast is enabled by default. Press **C** to disable it.
- **Light mode:** High contrast is disabled by default. Press **C** to enable it.
- **Original mode:** Original colors are preserved by default.

When a high-contrast variant is missing, CSS filters now apply to the available themed variant, including an inverted opposite-theme variant. The original image is used only in original mode or when no suitable variant exists.

The URL parameter `c=1` explicitly disables high contrast in dark mode.

Verified in Chromium with both XHTML and SVG pages. All tests passed.
