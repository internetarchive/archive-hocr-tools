# Add source URL metadata support

> Please implement the code as described by the comment on /home/user/src/archive-hocr-tools/bin/hocr-to-epub-fxl:3220
>
> The comment is:
> implement the optional CLI argument "--source-url URL". it should accept one or more source URLs. usually these are URLs of git repos. these source URLs should be added to the metadata of the generated EPUB and XHTML files, probably using Dublin Core metadata fields.
>
> Replace the comment with your implementation.
> Optimize for speed. Don't over-explore or over-check your work other than what is absolutely necessary to implement the comment.
> Once you are done, remove the comment.

<details><summary>2 previous messages</summary>

> I’ll check how the script handles CLI options and metadata, then add `--source-url` and run a focused check.
>
> <details><summary>Explored a file, 2 searches, ran 3 commands</summary>
>
> <details><summary>Explored a file, a search</summary>
>
> - Read `./bin/hocr-to-epub-fxl`
> - Searched for `dc:|dc\.|metadata|<head>|--author|args.author` in `hocr-to-epub-fxl`
>
> </details>
>
> - Ran `sed -n '830,848p;1628,1653p;1753,1766p;2040,2056p;2490,2507p' bin/hocr-to-epub-fxl; grep -nE 'doc_dc|infiles.*#|import escape' bin/hocr-to-epub-fxl; python3 -V; which python3.13`
>
> <details><summary>Explored a search</summary>
>
> - Searched for `escape_attr|</head>|reader_html_data =|source_url` in `hocr-to-epub-fxl`
>
> </details>
>
> - Ran `python3 - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> a=s.index('    # TODO implement the optional CLI argument "--source-url')
> b=s.index('    parser.add_argument(',s.index("        '--source-url'",a))
> s=s[:a]+'''    parser.add_argument(
>         '--source-url',
>         metavar='URL',
>         help='source URL for EPUB and XHTML metadata (repeat for multiple sources)',
>         action='append',
>         default=[],
>     )
>
> '''+s[b:]
> s=s.replace('def generate_xhtml_metadata(','''def xhtml_source_metadata(args):
>     return "".join(
>         f'<meta name="DC.source" content="{escape_attr(url)}"/>\\n'
>         for url in args.source_url
>     )
>
>
> def generate_xhtml_metadata(''')
> for indent in ('    ', '        '):
>     line=indent+"html_buf.write('<head>\\n')"
>     s=s.replace('\n'+line+'\n','\n'+line+'\n'+indent+'html_buf.write(xhtml_source_metadata(args))\n')
> s=s.replace('    # Bibliographic metadata','    lines.extend(xhtml_source_metadata(args).splitlines())\n    # Bibliographic metadata')
> s=s.replace('        # extra metadata\n        for tag in (args.doc_dc', '''        for url in args.source_url:
>             metadata_xml += f'<dc:source>{escape(url)}</dc:source>\\n'
>         # extra metadata
>         for tag in (args.doc_dc''')
> s=s.replace('        # set metadata: title\n        replacement =', '''        reader_html_data = reader_html_data.replace(
>             b"</head>", xhtml_source_metadata(args).encode("utf8") + b"</head>", 1
>         )
>         # set metadata: title
>         replacement =''')
> p.write_text(s)
> PY
> grep -nE 'source_metadata|dc:source|source-url' bin/hocr-to-epub-fxl
> python3 -m py_compile bin/hocr-to-epub-fxl; sed -n '1617,1629p;1679,1691p' bin/hocr-to-epub-fxl`
>
> - Ran `sed -i '/    lines.extend(xhtml_source_metadata(args).splitlines())/d; /    meta("DC.subject", args.doc_subject)/a\    for url in args.source_url:\n        meta("DC.source", url)' bin/hocr-to-epub-fxl
> git diff --check && python3 -m py_compile bin/hocr-to-epub-fxl; git status --short | head`
>
> </details>
</details>

Implemented `--source-url URL` in `bin/hocr-to-epub-fxl`. Repeat the option to provide multiple URLs.

Each URL is stored as `dc:source` in EPUB metadata and `DC.source` in XHTML metadata, with proper XML escaping.

Removed the TODO comment. Python compilation and `git diff --check` passed.

> in the `OEBPS/content.opf` file of an EPUB document, where can i set the canonical URL of the `OEBPS/content.opf` file? please add the declaration of the canonical URL around line 1919 of bin/hocr-to-epub-fxl

<details><summary>2 previous messages</summary>

> I’ll check the EPUB specification for how to identify the package file itself, then wire the declaration into the existing canonical URL option.
>
> <details><summary>Explored a search, ran a command, searched the web</summary>
>
> <details><summary>Explored a search</summary>
>
> - Searched for `content.opf\|canonical_url_base` in `hocr-to-epub-fxl`
>
> </details>
>
> Searched the web for `'IANA' in https://www.w3.org/TR/epub-33/`
>
> Searched the web for `'link relations'`
>
> Searched the web for `'link relations'`
>
> Searched the web for `'link relations'`
>
> - Ran `python3 - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text().replace('        # TODO add canonical URL of OEBPS/content.opf','''        package_attrs = ""
>         if args.canonical_url_base:
>             # EPUB's default link vocabulary has no canonical relation.
>             package_attrs = ' id="package-document" prefix="iana: https://www.iana.org/assignments/relation/"\\n'
>             opf_url = urllib.parse.urljoin(args.canonical_url_base, "OEBPS/content.opf")
>             opf_url = urllib.parse.quote(opf_url, safe=":/?&=+%;,@!$'()*[]")
>             metadata_xml += (
>                 f'<link refines="#package-document" rel="iana:canonical" '
>                 f'href="{escape_attr(opf_url)}" media-type="application/oebps-package+xml"/>\\n'
>             )''').replace('            " unique-identifier=\'bookid\'\\n"','            " unique-identifier=\'bookid\'\\n"\n            f"{package_attrs}"')
> p.write_text(s)
> PY
> grep -n package_attrs bin/hocr-to-epub-fxl; python3 -m py_compile bin/hocr-to-epub-fxl && git diff --check`
>
> Searched the web for `'refines attribute'`
>
> </details>
</details>

Added the canonical URL declaration inside `<metadata>` at `bin/hocr-to-epub-fxl:1919`, using the existing `--canonical-url-base` option.

For example, `--canonical-url-base https://example.org/book/` generates:

```xml
<link refines="#package-document"
      rel="iana:canonical"
      href="https://example.org/book/OEBPS/content.opf"
      media-type="application/oebps-package+xml"/>
```

EPUB 3.3 allows [custom link relationships](https://www.w3.org/TR/epub-33/#sec-link-elem), so I declared the `iana` prefix on `<package>`. Reader support may vary.

Python compilation and `git diff --check` passed.

> hmm, that seems a bit ugly/hacky... try harder to find a simpler way to declare the canonical URL of an EPUB content.opf file

<details><summary>4 previous messages</summary>

> I’ll check whether EPUB defines a simpler declaration for the OPF file itself and whether the current `refines` link actually means what we intended.
>
> <details><summary>Ran a command, searched the web</summary>
>
> Searched the web for `EPUB OPF "canonical" URL package document rel canonical self link epub metadata site:w3.org`
>
> Searched the web for `https://www.w3.org/TR/epub-33/`
>
> Searched the web for `https://www.w3.org/TR/epub-33/`
>
> Searched the web for `https://www.w3.org/TR/epub-33/`
>
> - Ran `sed -n '1918,1933p;2043,2051p' bin/hocr-to-epub-fxl`
>
> </details>
>
> EPUB reserves the `schema` prefix and lets `refines` point directly to `content.opf`. I’ll use that to record the file’s URL in one element. It identifies the URL, though it doesn’t tell search engines to prefer it over duplicates.
>
> <details><summary>Ran a command</summary>
>
> - Ran `python3 - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> a=s.index('        package_attrs = ""')
> b=s.index('            opf_url =',a)
> s=s[:a]+'''        if args.canonical_url_base:
> '''+s[b:]
> a=s.index('            metadata_xml += (',a)
> b=s.index('        for url in args.source_url:',a)
> s=s[:a]+'''            metadata_xml += f'<meta refines="content.opf" property="schema:url">{escape(opf_url)}</meta>\\n'
> '''+s[b:]
> s=s.replace('            f"{package_attrs}"\n','')
> p.write_text(s)
> PY
> python3 -m py_compile bin/hocr-to-epub-fxl && git diff --check
> python3 - <<'PY'
> import urllib.parse, textwrap, types, xml.etree.ElementTree as ET
> from xml.sax.saxutils import escape
> s=open('bin/hocr-to-epub-fxl').read()
> a=s.index('        metadata_xml = ""')
> for base in ['', 'https://example.org/a & b/']:
>     args=types.SimpleNamespace(canonical_url_base=base)
>     exec(textwrap.dedent(s[a:s.index('        for url in args.source_url:',a)]))
>     if base:
>         node=ET.fromstring(metadata_xml)
>         assert node.text=='https://example.org/a%20&%20b/OEBPS/content.opf' and node.get('refines')=='content.opf'
>     else: assert not metadata_xml
> PY`
>
> </details>
</details>

Simplified the implementation at `bin/hocr-to-epub-fxl:1919` to a single metadata element:

```xml
<meta refines="content.opf" property="schema:url">https://example.org/OEBPS/content.opf</meta>
```

No custom namespace, prefix declaration, or package ID is needed. EPUB 3.3 already reserves the `schema` prefix and supports relative URLs in [`refines`](https://www.w3.org/TR/epub-33/#attrdef-refines).

**One distinction:** [`schema:url`](https://schema.org/url) identifies the document’s URL. EPUB has no native equivalent of HTML’s `rel="canonical"`.

Compilation and focused XML checks passed.

> > schema:url identifies the document’s URL
>
> what does "document" mean here? the EPUB document (then that URL would have to be the URL of the EPUB file) or the content.opf document inside the EPUB file (normally the content.opf file is stored inside a packed EPUB file, and only if the EPUB file is unpacked, then the content.opf file is accessible....)

<details><summary>2 previous messages</summary>

> I’ll check the wording for `refines` and how EPUB resolves a path inside the archive.
>
> <details><summary>Searched the web</summary>
>
> Searched the web for `'primary expression' in https://www.w3.org/TR/epub-33/`
>
> </details>
</details>

Here, I meant the **`content.opf` file itself**, called the *package document* in EPUB terminology.

The distinction comes from the `refines` attribute.

**With `refines` — the package document**

```xml
<meta refines="content.opf" property="schema:url">
  https://example.org/book/OEBPS/content.opf
</meta>
```

**Without `refines` — the EPUB publication**

```xml
<meta property="schema:url">
  https://example.org/book.epub
</meta>
```

According to [EPUB 3.3 §5.3.6](https://www.w3.org/TR/epub-33/#attrdef-refines), `refines` identifies the resource being described. Relative URLs resolve against the package document’s own location, including inside a packed EPUB.

The external HTTPS URL only makes sense if you also publish the unpacked EPUB at that location. Packing the EPUB does not invalidate that metadata.

The current implementation is therefore intended for precisely your use case, although `schema:url` still lacks explicit canonical semantics.

> ok, and `refines="content.opf"` is unviversally understood as "the package document of the EPUB"?

No. `refines="content.opf"` is a **relative URL**, not a reserved identifier for the EPUB package document.

It resolves to the package document itself only because the current file is named `content.opf`.

| Package document path | Self-referencing attribute |
|---|---|
| `OEBPS/content.opf` | `refines="content.opf"` |
| `EPUB/package.opf` | `refines="package.opf"` |
| `book.opf` | `refines="book.opf"` |

The [EPUB 3.3 specification](https://www.w3.org/TR/epub-33/#attrdef-refines) defines the URL resolution mechanism, but universal reading-system support for this particular metadata usage is not guaranteed.

I was too confident in my previous answer. This is a plausible interpretation of the standard, not an established convention for declaring the package document’s canonical URL.

> ok, i dont like abusing `<meta property="schema:url">` to set the canonical URL of the current file ("self URL"), lets go back to `<link rel="iana:canonical" ...>` which seems closer to `<link rel="canonical" ...>` in HTML

<details><summary>2 previous messages</summary>

> I’ll switch back to `iana:canonical` and keep `refines="content.opf"` so the link targets the package file without adding an ID.
>
> <details><summary>Edited a file, explored a search, ran a command</summary>
>
> <details><summary>Explored a search</summary>
>
> - Searched for `iana:\|schema:url` in `hocr-to-epub-fxl`
>
> </details>
>
> - Wrote `./bin/hocr-to-epub-fxl` (+4 -1)
>
> - Ran `python3 -m py_compile bin/hocr-to-epub-fxl && git diff --check && python3 - <<'PY'
> import urllib.parse, textwrap, types, xml.etree.ElementTree as ET
> from xml.sax.saxutils import escape
> s=open('bin/hocr-to-epub-fxl').read()
> exec(s[s.index('def escape_attr('):s.index('def xhtml_source_metadata(')])
> a=s.index('        metadata_xml = ""')
> for base in ['', 'https://example.org/a & b/']:
>     args=types.SimpleNamespace(canonical_url_base=base)
>     exec(textwrap.dedent(s[a:s.index('        for url in args.source_url:',a)]))
>     root=ET.fromstring(f'<package{package_prefix}><metadata>{metadata_xml}</metadata></package>')
>     if base:
>         assert root.get('prefix').startswith('iana: ')
>         assert root[0][0].attrib == dict(rel='iana:canonical', refines='content.opf', href='https://example.org/a%20&%20b/OEBPS/content.opf')
>     else: assert not package_prefix and not metadata_xml
> PY`
>
> </details>
</details>

Replaced `schema:url` with:

```xml
<link rel="iana:canonical" refines="content.opf"
      href="https://example.org/book/OEBPS/content.opf"/>
```

The `iana` prefix is declared on `<package>` only when `--canonical-url-base` is supplied.

Compilation and XML checks passed.

> i guess we dont need the `refines="content.opf"` attribute in `<link rel="iana:canonical" ...>` at all, i would interpret `<link rel="iana:canonical" ...>` just like `<link rel="canonical" ...>` in HTML ("the canonical URL of this file", "self URL")

<details><summary>2 previous messages</summary>

> I’ll check what EPUB says an unqualified `<link>` describes before removing `refines`.
>
> <details><summary>Searched the web</summary>
>
> Searched the web for `https://www.w3.org/TR/epub-33/`
>
> </details>
</details>

I would keep `refines="content.opf"`.

Unlike HTML, [EPUB 3.3](https://www.w3.org/TR/epub-33/#sec-link-elem) defines `<link>` relationships relative to the **EPUB publication** by default, rather than the file containing the declaration.

Without `refines`, the canonical URL could therefore be interpreted as belonging to the entire publication.

Your interpretation is intuitive from an HTML perspective, but keeping `refines` makes the intended subject explicit. I’ve left the implementation unchanged.

> ok, but then i prefer your previous `refines="#package-document"` solution, where the document can refer to itself without knowing its filename. also, if we use the filename in `refines="content.opf"` then it is not clear in which directory that file should be expected (in the OEBPS/ subdirectory? in the EPUB root directory? somewhere else? what about filename collisions? ...)

<details><summary>2 previous messages</summary>

> I’ll restore `refines="#package-document"` and add the matching ID to `<package>` when a canonical URL is configured.
>
> <details><summary>Explored a search, ran a command</summary>
>
> <details><summary>Explored a search</summary>
>
> - Searched for `package_prefix|iana:canonical|package-document|unique-identifier=` in `hocr-to-epub-fxl`
>
> </details>
>
> - Ran `sed -i 's/package_prefix/package_attrs/g; s/ prefix="iana:/ id="package-document" prefix="iana:/; s/refines="content.opf"/refines="#package-document"/' bin/hocr-to-epub-fxl
> python3 -m py_compile bin/hocr-to-epub-fxl && git diff --check && python3 - <<'PY'
> import urllib.parse, textwrap, types, xml.etree.ElementTree as ET
> from xml.sax.saxutils import escape
> s=open('bin/hocr-to-epub-fxl').read()
> exec(s[s.index('def escape_attr('):s.index('def xhtml_source_metadata(')])
> a=s.index('        metadata_xml = ""')
> for base in ['', 'https://example.org/book/']:
>     args=types.SimpleNamespace(canonical_url_base=base)
>     exec(textwrap.dedent(s[a:s.index('        for url in args.source_url:',a)]))
>     root=ET.fromstring(f'<package{package_attrs}><metadata>{metadata_xml}</metadata></package>')
>     if base:
>         assert root[0][0].get('refines') == '#'+root.attrib['id'] == '#package-document'
>         assert root[0][0].get('href') == base+'OEBPS/content.opf'
>     else: assert not package_attrs and not metadata_xml
> PY`
>
> </details>
</details>

Restored the filename-independent self-reference:

```xml
<package id="package-document"
         prefix="iana: https://www.iana.org/assignments/relation/"
         ...>
  <metadata>
    <link rel="iana:canonical"
          refines="#package-document"
          href="https://example.org/book/OEBPS/content.opf"/>
  </metadata>
</package>
```

The reference now remains valid if the OPF file is renamed or relocated. Both the ID and prefix are emitted only when `--canonical-url-base` is supplied.

Compilation and XML checks passed.

> also add the canonical URL of OEBPS/nav.xhtml around line 2070

<details><summary>2 previous messages</summary>

> I’ll add the canonical link to the navigation page’s `<head>` using the existing `--canonical-url-base` option.
>
> <details><summary>Edited a file, explored a file, a search, ran a command</summary>
>
> <details><summary>Explored a file, a search</summary>
>
> - Read `./bin/hocr-to-epub-fxl`
> - Searched for `nav.xhtml\|opf_url` in `hocr-to-epub-fxl`
>
> </details>
>
> - Wrote `./bin/hocr-to-epub-fxl` (+4 -1)
>
> - Ran `python3 -m py_compile bin/hocr-to-epub-fxl && git diff --check && python3 - <<'PY'
> import io, urllib.parse, textwrap, types, xml.etree.ElementTree as ET
> from xml.sax.saxutils import escape
> s=open('bin/hocr-to-epub-fxl').read()
> exec(s[s.index('def escape_attr('):s.index('def xhtml_source_metadata(')])
> a=s.rindex('        if args.canonical_url_base:',0,s.index('nav_url ='))
> for base in ['', 'https://example.org/a & b/']:
>     args=types.SimpleNamespace(canonical_url_base=base)
>     html_buf=io.StringIO()
>     exec(textwrap.dedent(s[a:s.index('        html_buf.write(xhtml_source_metadata',a)]))
>     if base: assert ET.fromstring(html_buf.getvalue()).attrib==dict(rel='canonical',href='https://example.org/a%20&%20b/OEBPS/nav.xhtml')
>     else: assert not html_buf.getvalue()
> PY`
>
> </details>
</details>

Added the canonical link at `bin/hocr-to-epub-fxl:2070`:

```html
<link rel="canonical" href="https://example.org/book/OEBPS/nav.xhtml"/>
```

Emitted only when `--canonical-url-base` is supplied. Compilation and XML checks passed.

> i have tried to validate a generated EPUB file with [https://github.com/veripublica/epubveri](https://github.com/veripublica/epubveri), but it shows these errors in our generated OEBPS/content.opf file, see the "FIXME ERROR" comments:
> ```xml
> <?xml version='1.0' encoding='utf-8'?>
> <package version='3.0'
>  xmlns='http://www.idpf.org/2007/opf'
>  unique-identifier='bookid'
>  id="package-document"
>  prefix="iana: https://www.iana.org/assignments/relation/"
> >
>   <metadata xmlns:dc='http://purl.org/dc/elements/1.1/'>
>
> <!-- FIXME ERROR RSC-005: @refines target "package-document" does not exist [OEBPS/content.opf:9:1] -->
> <!--
> <link rel="iana:canonical" refines="#package-document" href="https://milahu.github.io/shawn-baker-die-fleischfresser-diaet-2021/OEBPS/content.opf"/>
> -->
>
> <!-- FIXME ERROR OPF-027: unknown link relationship 'canonical' [OEBPS/content.opf:12:1] -->
> <!--
> <link rel="canonical" href="https://milahu.github.io/shawn-baker-die-fleischfresser-diaet-2021/OEBPS/content.opf"/>
> -->
>
> <!-- no error -->
> <meta refines="OEBPS/content.opf" property="schema:url">https://milahu.github.io/shawn-baker-die-fleischfresser-diaet-2021/OEBPS/content.opf</meta>
> ```
>
> so i guess we should just use the `<meta refines="OEBPS/content.opf"` version, where `OEBPS/content.opf` is the file path relative to the EPUB root directory (this makes most sense to me)

<details><summary>2 previous messages</summary>

> I’ll check how EPUB resolves `refines` and what epubveri validates. The key question is whether `OEBPS/content.opf` would resolve to `OEBPS/OEBPS/content.opf`.
>
> <details><summary>Ran 2 commands, searched the web</summary>
>
> - Ran `sed -n '1916,1932p;2039,2050p' bin/hocr-to-epub-fxl; which epubveri epubcheck; ls -d ../*epub*`
>
> Searched the web for `https://github.com/veripublica/epubveri`
>
> - Ran `python3 - <<'PY'
> from pathlib import Path
> p=Path('bin/hocr-to-epub-fxl')
> s=p.read_text()
> a=s.index('        package_attrs = ""')
> b=s.index('            opf_url =',a)
> s=s[:a]+'        if args.canonical_url_base:\n'+s[b:]
> a=s.index('            metadata_xml += f\'<link rel="iana:canonical"')
> b=s.index('        for url in args.source_url:',a)
> s=s[:a]+'''            # refines resolves relative to the package document (EPUB 3.3 §5.2).
>             metadata_xml += f'<meta refines="./content.opf" property="schema:url">{escape(opf_url)}</meta>\\n'
> '''+s[b:]
> s=s.replace('            f"{package_attrs}"\n','')
> p.write_text(s)
> PY
> python3 -m py_compile bin/hocr-to-epub-fxl && git diff --check && python3 - <<'PY'
> import urllib.parse, textwrap, types, xml.etree.ElementTree as ET
> from xml.sax.saxutils import escape
> s=open('bin/hocr-to-epub-fxl').read()
> a=s.index('        metadata_xml = ""')
> for base in ['', 'https://example.org/a & b/']:
>     args=types.SimpleNamespace(canonical_url_base=base)
>     exec(textwrap.dedent(s[a:s.index('        for url in args.source_url:',a)]))
>     if base:
>         node=ET.fromstring(metadata_xml)
>         assert node.text=='https://example.org/a%20&%20b/OEBPS/content.opf'
>         assert urllib.parse.urljoin(node.text,node.get('refines'))==node.text
>     else: assert not metadata_xml
> assert 'package_attrs' not in s
> PY`
>
> </details>
</details>

Switched to `schema:url` and removed the package ID and IANA prefix.

```xml
<meta refines="./content.opf" property="schema:url">https://example.org/book/OEBPS/content.opf</meta>
```

I used `./content.opf` because [EPUB 3.3 §5.2](https://www.w3.org/TR/epub-33/#sec-package-doc-urls) explicitly resolves relative URLs against the package document itself.

| `refines` | Resolved path |
|---|---|
| `./content.opf` | `OEBPS/content.opf` |
| `OEBPS/content.opf` | `OEBPS/OEBPS/content.opf` |

The absence of a validator error doesn't establish that the latter resolves correctly.

Compilation, XML parsing, and URL resolution checks passed. epubveri was unavailable locally.

> do we have to use `<meta refines="./content.opf"`? or can we use the more compact `<meta refines="content.opf"`? what is the default meaning of the `refines` attribute? does it mean "filenames relative to the directory of this file" by default....?

Yes, `refines="content.opf"` is sufficient. The leading `./` is redundant.

[EPUB 3.3 §5.3.6](https://www.w3.org/TR/epub-33/#attrdef-refines) defines `refines` as a relative URL identifying the resource or element being described. [§5.2](https://www.w3.org/TR/epub-33/#sec-package-doc-urls) defines the package document itself as the base URL.

For `OEBPS/content.opf`:

| `refines` | Resolved target |
|---|---|
| `content.opf` | `OEBPS/content.opf` |
| `./content.opf` | `OEBPS/content.opf` |
| `nav.xhtml` | `OEBPS/nav.xhtml` |
| `../index.xhtml` | `index.xhtml` |
| `#bookid` | Element with `id="bookid"` in the current file |
| *omitted* | The EPUB publication as a whole |

So yes, filenames are relative to the directory containing the current package document by default.

I would use the compact form:

```xml
<meta refines="content.opf" property="schema:url">https://example.org/book/OEBPS/content.opf</meta>
```

> ok, so lets use the compact form `<meta refines="content.opf"`

<details><summary>2 previous messages</summary>

> I’ll remove the leading `./` and check that the compact reference resolves to the same file.
>
> <details><summary>Ran a command</summary>
>
> - Ran `sed -i 's|refines="\./content\.opf" property="schema:url"|refines="content.opf" property="schema:url"|' bin/hocr-to-epub-fxl
> grep -n 'refines="content.opf" property="schema:url"' bin/hocr-to-epub-fxl && python3 -m py_compile bin/hocr-to-epub-fxl && python3 -c 'from urllib.parse import urljoin; base="https://example.org/OEBPS/content.opf"; assert urljoin(base,"content.opf")==urljoin(base,"./content.opf")==base'`
>
> </details>
</details>

Updated `bin/hocr-to-epub-fxl:1924` to use `refines="content.opf"`. Compilation and URL resolution checks passed.
