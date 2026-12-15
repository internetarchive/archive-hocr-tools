# XHTML metadata storage

**User:** Anonymous  
**Created:** 2026/12/15 19:46:53  
**Updated:** 2026/12/15 21:46:15  
**Exported:** 2026/12/16 18:59:40  
**Link:** [<https://chatgpt.com/c/6b218b1c-bb24-83eb-9eca-d6c8df3c06db>](https://chatgpt.com/c/6b218b1c-bb24-83eb-9eca-d6c8df3c06db)

## Prompt:

12/15/2026, 7:50:59 PM

in an XHTML file, where should i store metadata?

currently i have this based on [<https://html.spec.whatwg.org/#metadata-content>](https://html.spec.whatwg.org/#metadata-content)

``` xml
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en">
<head xmlns:r="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:dc="http://purl.org/dc/elements/1.1/">
<title>365 Small Habits for a Better Life</title>
<r:RDF>
<dc:title id="book-title">365 Small Habits for a Better Life</dc:title>
<meta refines="#book-title" property="title-type">main</meta>
<dc:title id="book-subtitle">Small Daily Actions That Create Extraordinary Results</dc:title>
<meta refines="#book-subtitle" property="title-type">subtitle</meta>
<dc:creator id="creator0">Lauren Tanner</dc:creator>
<meta refines="#creator0" property="role" scheme="marc:relators">aut</meta>
<dc:language>en</dc:language>
<dc:identifier id="bookid">urn:isbn:9798182310062</dc:identifier>
<dc:publisher>Amazon</dc:publisher>
<meta property="dcterms:modified">2026-12-14T08:49:16Z</meta>
<dc:date>2026-06-19</dc:date>
<meta property="dcterms:extent">248 pages</meta>
<dc:creator>hocr-to-epub-fxl</dc:creator>
</r:RDF>
</head>
</html>
```

...or are there better solutions?

i simply want to copy all metadata from the `<metadata>` tag in my EPUB's OEBPS/content.opf file:

``` xml
<?xml version='1.0' encoding='utf-8'?>
<package version='3.0'
 xmlns='http://www.idpf.org/2007/opf'
 unique-identifier='bookid'
>
<metadata xmlns:dc='http://purl.org/dc/elements/1.1/'>
<dc:title id="book-title">365 Small Habits for a Better Life</dc:title>
<meta refines="#book-title" property="title-type">main</meta>
<dc:title id="book-subtitle">Small Daily Actions That Create Extraordinary Results</dc:title>
<meta refines="#book-subtitle" property="title-type">subtitle</meta>
<!-- ... -->
<dc:creator id="creator0">Lauren Tanner</dc:creator>
<meta refines="#creator0" property="role" scheme="marc:relators">aut</meta>
<dc:language>en</dc:language>
<dc:identifier id="bookid">urn:isbn:9798182310062</dc:identifier>
<dc:publisher>Amazon</dc:publisher>
<meta property="dcterms:modified">2026-12-14T08:49:16Z</meta>
<dc:date>2026-06-19</dc:date>
<meta property="dcterms:extent">248 pages</meta>
<dc:creator>hocr-to-epub-fxl</dc:creator>
</metadata>
<!-- ... -->
```

## Response:

12/15/2026, 7:51:04 PM

> **Searched 2 websites**
>
> Worked for 5s

For your use case, I would distinguish between two goals:

- **Providing metadata to XHTML-aware applications** using standard HTML metadata elements.
- **Preserving the original EPUB metadata losslessly**, including namespaces, IDs, refinements, properties, and schemes.

Since you simply want to copy the entire `<metadata>` element from `content.opf`, I would prioritize the second goal.

Your current approach is valid as far as XML well-formedness is concerned, but it is neither conforming XHTML metadata nor valid RDF/XML.

## 1. Why I would avoid `<r:RDF>`

There are three problems with your current approach:

- `<r:RDF>` is not a permitted metadata-content element in the XHTML `<head>`.
- Wrapping arbitrary XML in `<r:RDF>` does not turn it into valid RDF/XML.
- Your `<meta>` elements inherit the XHTML namespace rather than the original OPF namespace. Consequently, you are changing their semantics when copying them.

EPUB metadata uses its own vocabulary and refinement mechanism, which is not directly interchangeable with HTML metadata or RDF/XML.

## 2. Recommended solution: `<script type="application/xml">`

HTML explicitly supports using `<script>` elements as **non-executable data blocks**. These are permitted inside `<head>` and can contain data in formats other than JavaScript, identified by their MIME type. <Cite ref="turn923204view0"/>

This means you can embed your original OPF metadata as XML using a CDATA section:

Advantages:

- Standards-compliant XHTML.
- Preserves the original OPF XML structure.
- Preserves namespaces, refinements, attributes and element order.
- Does not execute JavaScript.
- Does not render visible content.
- Avoids ID collisions with elements in the XHTML document.
- Allows straightforward extraction and reconstruction.

The only disadvantage is that the embedded XML is stored as text rather than as native XML child nodes. It also won't be automatically recognized as bibliographic metadata by generic HTML applications.

### Extracting the metadata using Python

You now have the original metadata as an XML element.

## 3. Alternative: embed the OPF namespace directly

If XHTML conformance is not important to you, and you primarily process your XHTML files using XML tools, you could simply do this:

This is well-formed, namespace-aware XML, but **not conforming XHTML**.

The advantage is that you can directly query the metadata using XPath without an additional XML parsing step:

I would still prefer this over your original RDF approach if you are working with a custom XML-processing pipeline.

## 4. Alternative: standard HTML metadata

If interoperability with browsers, search engines and other HTML applications is important, you could convert the metadata into standard HTML elements:

However, Dublin Core names depend on external metadata conventions, and this approach is not inherently lossless. You would need to define your own mapping for EPUB-specific features such as `refines`, `scheme`, and `title-type`.

Other semantic metadata formats worth considering are RDFa and JSON-LD, but both require conversion.

## 5. Comparison

| Approach | Conforming XHTML | Preserves OPF structure | Native XML nodes |
|----|:--:|:--:|:--:|
| `<r:RDF>` (your version) | No | No | Yes |
| `<metadata xmlns="…opf">` | No | Yes | Yes |
| `<script type="application/xml">` | Yes | Yes | No |
| HTML `<meta>` | Yes\* | No | Yes |
| RDFa | With appropriate extensions | No | Yes |
| JSON-LD | Yes | No | No |
| External OPF file | Yes | Yes | Separate file |

\* Subject to the applicable metadata-name conventions.

## 6. Important detail when copying OPF metadata

The original `<metadata>` element can depend on information inherited from its parent `<package>` element, such as:

- Default XML namespace (`xmlns`)
- Additional namespace declarations
- EPUB vocabulary mappings (`prefix`)
- Language (`xml:lang`)
- The primary identifier reference (`unique-identifier`)
- The original package document's location for relative URLs

The EPUB specification defines some of this context at the package level rather than within the metadata element itself. <Cite ref="turn923204view1"/>

Consequently, copying the metadata subtree alone is not necessarily sufficient to preserve its complete semantics for every EPUB. You may need to preserve that additional context, too.

Also, when generating CDATA sections programmatically, account for any occurrence of `]]>` in the serialized source.

## My recommendation

For a standalone XHTML file generated from an EPUB, I would use:

This gives you both ordinary HTML metadata for interoperability and the original EPUB metadata for archival and round-trip conversion purposes, without inventing a new metadata vocabulary or abusing RDF.

**Relevant specifications:**

- [WHATWG HTML - Metadata content](https://html.spec.whatwg.org/#metadata-content)
- [WHATWG HTML - The script element](https://html.spec.whatwg.org/multipage/scripting.html#the-script-element)
- [W3C EPUB 3.3 - The metadata element](https://www.w3.org/TR/epub-33/#sec-metadata-elem)

## Prompt:

12/15/2026, 7:54:55 PM

# Selected text:

## Selection 1

Providing metadata to XHTML-aware applications using standard HTML metadata elements.

## My request:

- **Providing metadata to XHTML-aware applications** using standard HTML metadata elements.

yes, that first goal is my priority. copying all metadata XML tags from OEBPS/content.opf was just a nice quickfix, but if most HTML readers dont understand this metadata then it is mostly useless... so lets go "the hard way" and generate separate metadata tags for XHTML.

currently i generate the EPUB metadata XML tags with this python code:


    # set metadata
    metadata_xml = ""
    if args.doc_title:
        metadata_xml += f'<dc:title id="book-title">{escape(args.doc_title)}</dc:title>\n'
        metadata_xml += '<meta refines="#book-title" property="title-type">main</meta>\n'
    if args.doc_subtitle:
        metadata_xml += f'<dc:title id="book-subtitle">{escape(args.doc_subtitle)}</dc:title>\n'
        metadata_xml += '<meta refines="#book-subtitle" property="title-type">subtitle</meta>\n'
    if args.doc_subject:
        metadata_xml += f"<dc:subject>{escape(args.doc_subject)}</dc:subject>\n"
    if args.doc_description:
        metadata_xml += f"<dc:description>{escape(args.doc_description)}</dc:description>\n"
    creators = {
        "": args.doc_creator,
        "aut": args.doc_author,
    }
    for role, vals in creators.items():
        if vals is None: continue
        if role == "":
            for creator in vals:
                metadata_xml += f"<dc:creator>{escape(creator)}</dc:creator>\n"
        else:
            creator_idx = 0
            for creator in vals:
                metadata_xml += f'<dc:creator id="creator{creator_idx}">{escape(creator)}</dc:creator>\n'
                metadata_xml += f'<meta refines="#creator{creator_idx}" property="role" scheme="marc:relators">{role}</meta>\n'
                creator_idx += 1
    contributors = {
        "ctb": args.doc_contributor,
        "trl": args.doc_translator,
        "edt": args.doc_editor,
        "ill": args.doc_illustrator,
        "pht": args.doc_photographer,
        "aui": args.doc_introducer, # Preface author
    }
    contributor_idx = 0
    for role, vals in contributors.items():
        if vals is None: continue
        for contributor in vals:
            metadata_xml += f'<dc:contributor id="contributor{contributor_idx}">{escape(contributor)}</dc:contributor>\n'
            metadata_xml += f'<meta refines="#contributor{contributor_idx}" property="role" scheme="marc:relators">{role}</meta>\n'
            contributor_idx += 1
    if args.doc_language:
        metadata_xml += f"<dc:language>{escape(args.doc_language)}</dc:language>\n"
    if args.doc_isbn:
        metadata_xml += f'<dc:identifier id="bookid">urn:isbn:{escape(args.doc_isbn)}</dc:identifier>\n'
    elif args.doc_identifier:
        metadata_xml += f'<dc:identifier id="bookid">{escape(args.doc_identifier)}</dc:identifier>\n'
    if args.doc_asin:
        metadata_xml += f'<meta name="amazon:asin" content="{args.doc_asin.replace("\"", "&quot;")}"/>\n'
    if args.doc_publisher:
        metadata_xml += f'<dc:publisher>{escape(args.doc_publisher)}</dc:publisher>\n'
    if args.doc_modified:
        doc_modified = to_utc_string(args.doc_modified)
        metadata_xml += f'<meta property="dcterms:modified">{escape(doc_modified)}</meta>\n'
    if args.doc_date:
        metadata_xml += f'<dc:date>{escape(args.doc_date)}</dc:date>\n'
    if args.doc_edition:
        metadata_xml += f'<meta property="dcterms:edition">{escape(args.doc_edition)}</meta>\n'
    if args.doc_extent:
        metadata_xml += f'<meta property="dcterms:extent">{escape(args.doc_extent)}</meta>\n'
    if args.doc_rights:
        metadata_xml += f'<dc:rights>{escape(args.doc_rights)}</dc:rights>\n'
    if args.doc_cover_image:
        cover_base = os.path.splitext(os.path.basename(args.doc_cover_image))[0]
        if cover_base in page_basenames:
            # cover image was already added
            # manifest_items.append(f"<item id='img{i+1}'
            cover_base_idx = page_basenames.index(cover_base)
            cover_item_id = f"img{cover_base_idx+1}"
            # print(f"using existing cover image {cover_item_id}")
        else:
            # add cover image
            # NOTE we dont scale the cover image
            # TODO avoid item ID collisions
            cover_item_id = "cover-image"
            cover_basename = os.path.basename(args.doc_cover_image)
            cover_format = os.path.splitext(cover_basename)[1].lstrip(".").lower()
            if cover_format == "jpg":
                cover_format = "jpeg"
            # TODO avoid file path collisions
            img_path = f"OEBPS/images/{cover_basename}"
            with open(args.doc_cover_image, "rb") as f:
                zf.writestr(img_path, f.read(), compress_type=zipfile.ZIP_STORED)
            manifest_items.append(f"<item id='{cover_item_id}' href='images/{cover_basename}' media-type='image/{cover_format}'/>")
            # print(f"adding cover image {cover_item_id}")
        metadata_xml += f'<meta name="cover" content="{cover_item_id}"/>\n'
    # extra metadata
    for tag in (args.doc_dc or []):
        key, val = tag.split("=", 1)
        metadata_xml += f'<dc:{key}>{escape(val)}</dc:{key}>\n'
    for tag in (args.doc_property or []):
        key, val = tag.split("=", 1)
        metadata_xml += f'<meta property="{key}">{escape(val)}"</meta>\n'
    for tag in (args.doc_meta or []):
        key, val = tag.split("=", 1)
        metadata_xml += f'<meta name="{key}" content="{val.replace("\"", "&quot;")}"/>\n'

    metadata_xml += (
        # TODO add version to dc:creator
        # TODO? rename dc:creator to dc:generator
        "<dc:creator>hocr-to-epub-fxl</dc:creator>\n"
        # "<meta name='cover' content='img1'/>\n"
    )

so now i need some python code to encode the same book metadata into XHTML tags, which i can simply put into my `<head>` tag

## Response:

12/15/2026, 7:55:01 PM

> **Searched 2 websites**
>
> Worked for 5s

For this purpose, I would generate XHTML metadata directly from your `args` object, independently of the EPUB metadata generation.

I recommend combining three metadata vocabularies:

- **Standard HTML metadata** (`author`, `description`, `keywords`, `generator`, `title`) for general HTML applications.
- **Dublin Core / DCMI Metadata Terms** (`DC.*`, `DCTERMS.*`) for bibliographic metadata.
- **Schema.org microdata** optionally, if you also want machine-readable book-specific information such as ISBN, edition, and contributor roles.

For your existing code, the first two are particularly convenient because they use ordinary, self-closing XHTML `<meta>` tags, without requiring additional XML namespaces or changes to your document structure.

One important distinction: browsers and generic HTML readers do not necessarily recognize all bibliographic metadata, even when it follows an established metadata vocabulary. HTML itself defines only a relatively small set of metadata names.

## 1. Mapping EPUB metadata to XHTML

I would use the following mapping for your arguments. Where an ordinary HTML equivalent exists, I would generate both the HTML and Dublin Core versions.

| Argument           | HTML metadata     | Extended metadata                  |
|--------------------|-------------------|------------------------------------|
| `doc_title`        | `<title>`         | `DC.title`                         |
| `doc_subtitle`     | Part of `<title>` | `DCTERMS.alternative`\*            |
| `doc_subject`      | `keywords`        | `DC.subject`                       |
| `doc_description`  | `description`     | `DC.description`                   |
| `doc_creator`      | \-                | `DC.creator`                       |
| `doc_author`       | `author`          | `DC.creator`                       |
| `doc_contributor`  | \-                | `DC.contributor`                   |
| `doc_translator`   | \-                | `DC.contributor`, `translator`\*   |
| `doc_editor`       | \-                | `DC.contributor`, `editor`\*       |
| `doc_illustrator`  | \-                | `DC.contributor`, `illustrator`\*  |
| `doc_photographer` | \-                | `DC.contributor`, `photographer`\* |
| `doc_introducer`   | \-                | `DC.contributor`, `introducer`\*   |
| `doc_language`     | `<html lang="…">` | `DC.language`                      |
| `doc_isbn`         | \-                | `DC.identifier`, `isbn`\*          |
| `doc_identifier`   | \-                | `DC.identifier`                    |
| `doc_asin`         | \-                | `amazon:asin`\*                    |
| `doc_publisher`    | \-                | `DC.publisher`                     |
| `doc_modified`     | \-                | `DCTERMS.modified`                 |
| `doc_date`         | \-                | `DC.date`                          |
| `doc_edition`      | \-                | `edition`\*                        |
| `doc_extent`       | \-                | `DCTERMS.extent`                   |
| `doc_rights`       | \-                | `DC.rights`                        |
| `doc_cover_image`  | \-                | `og:image` (RDFa)                  |
| `doc_dc`           | \-                | `DC.*`                             |
| `doc_property`     | \-                | Converted property names           |
| `doc_meta`         | Original name     | \-                                 |
| Software name      | `generator`       | \-                                 |

\* Custom conventions or approximate semantic mappings, rather than native HTML metadata names. In particular, `DCTERMS.alternative` represents an alternative title, not specifically a subtitle.

The Dublin Core Metadata Initiative explicitly documents encoding metadata using `<meta name="DC.element" content="…"/>` and `<meta name="DCTERMS.element" content="…"/>`, including repeated elements for multiple values. \<Cite refs={\["turn744276search0","turn744276search1"\]}/\>

## 2. Python implementation

This is designed as a drop-in equivalent to your existing EPUB metadata generation code, using the same `args` object and `to_utc_string()` function.

``` python
from xml.sax.saxutils import escape

def escape_attr(value):
    """Escape a value for a double-quoted XML attribute."""
    return escape(str(value), {
        '"': "&quot;",
        "\t": "&#9;",
        "\n": "&#10;",
        "\r": "&#13;",
    })

def generate_xhtml_metadata(args, cover_href=None):
    lines = []

    def meta(name, value):
        if value is not None and value != "":
            lines.append(
                f'<meta name="{escape_attr(name)}" '
                f'content="{escape_attr(value)}"/>'
            )

    def property_meta(prop, value):
        if value is not None and value != "":
            lines.append(
                f'<meta property="{escape_attr(prop)}" '
                f'content="{escape_attr(value)}"/>'
            )

    # Document title
    title = ": ".join(filter(None, [
        args.doc_title,
        args.doc_subtitle,
    ]))
    lines.append(f"<title>{escape(title)}</title>")

    # Dublin Core namespace declarations (DC-HTML convention)
    lines.append(
        '<link rel="schema.DC" '
        'href="http://purl.org/dc/elements/1.1/"/>'
    )
    lines.append(
        '<link rel="schema.DCTERMS" '
        'href="http://purl.org/dc/terms/"/>'
    )

    # Resource type
    meta("DC.type", "Text")

    # Title and subtitle
    meta("DC.title", args.doc_title)
    meta("DCTERMS.alternative", args.doc_subtitle)
    meta("subtitle", args.doc_subtitle)

    # Subject
    meta("keywords", args.doc_subject)
    meta("DC.subject", args.doc_subject)

    # Description
    meta("description", args.doc_description)
    meta("DC.description", args.doc_description)

    # Creators without a specified role
    for creator in (args.doc_creator or []):
        meta("DC.creator", creator)

    # Authors
    for author in (args.doc_author or []):
        meta("author", author)
        meta("DC.creator", author)

    # Contributors
    contributors = {
        "contributor": args.doc_contributor,
        "translator": args.doc_translator,
        "editor": args.doc_editor,
        "illustrator": args.doc_illustrator,
        "photographer": args.doc_photographer,
        "introducer": args.doc_introducer,
    }

    for role, vals in contributors.items():
        for contributor in (vals or []):
            meta("DC.contributor", contributor)
            # Custom metadata preserving the contributor role
            meta(role, contributor)

    # Language
    meta("DC.language", args.doc_language)

    # Identifiers
    if args.doc_isbn:
        meta("DC.identifier", f"urn:isbn:{args.doc_isbn}")
        meta("isbn", args.doc_isbn)
    elif args.doc_identifier:
        meta("DC.identifier", args.doc_identifier)

    # Amazon ASIN
    meta("amazon:asin", args.doc_asin)

    # Publisher
    meta("DC.publisher", args.doc_publisher)

    # Modification date
    if args.doc_modified:
        meta(
            "DCTERMS.modified",
            to_utc_string(args.doc_modified),
        )

    # Publication date
    meta("DC.date", args.doc_date)

    # Edition (custom metadata name)
    meta("edition", args.doc_edition)

    # Extent
    meta("DCTERMS.extent", args.doc_extent)

    # Rights
    meta("DC.rights", args.doc_rights)

    # Cover image (Open Graph / RDFa)
    if cover_href:
        property_meta("og:image", cover_href)

    # Extra Dublin Core metadata
    for tag in (args.doc_dc or []):
        key, val = tag.split("=", 1)
        meta(f"DC.{key}", val)

    # Extra EPUB property metadata
    for tag in (args.doc_property or []):
        key, val = tag.split("=", 1)

        if key.startswith("dcterms:"):
            key = "DCTERMS." + key.split(":", 1)[1]
        elif key.startswith("dc:"):
            key = "DC." + key.split(":", 1)[1]

        meta(key, val)

    # Extra HTML metadata
    for tag in (args.doc_meta or []):
        key, val = tag.split("=", 1)
        meta(key, val)

    # Generator
    meta("generator", "hocr-to-epub-fxl")

    return "\n".join(lines) + "\n"
```

Usage:

Or, with a cover image:

Then insert it directly into your XHTML:

If you use `og:image`, declare the Open Graph RDFa prefix as well:

## 3. Example generated XHTML

Using the metadata from your original example, the result would look like this:

No RDF container, no CDATA, and no additional XML namespace declarations for Dublin Core are necessary.

## 4. Important implementation details

### Multiple authors

You can simply repeat the `author` metadata element:

There is no need to generate IDs or use the EPUB `refines` mechanism. The HTML specification defines each `author` value as the name of an author. <Cite ref="turn744276search2"/>

### Dublin Core uses dots, not colons

When using the DC-HTML metadata convention:

Rather than:

The colon notation is used in other contexts, such as XML qualified names and RDFa properties.

### Edition is not a DCMI Metadata Term

Your existing EPUB code contains:

However, `edition` is not a defined DCMI Metadata Term. Schema.org provides a proper [`bookEdition`](https://schema.org/bookEdition) property.

For simple XHTML metadata, I used:

This is a custom convention, but at least it does not incorrectly claim to belong to the Dublin Core vocabulary.

### Cover images

The EPUB cover metadata refers to a manifest item ID:

In standalone XHTML, there is no OPF manifest. Therefore, the metadata should reference the actual image URL instead:

This is primarily intended for Open Graph consumers, not ordinary ebook readers.

### Generator

Your existing TODO about the generator is easily resolved for XHTML because HTML has a native metadata name specifically for this purpose:

Or, with a version:

### Attribute escaping

In your existing EPUB code, you sometimes use:

This does not escape ampersands or less-than characters. I would replace those occurrences with the `escape_attr()` helper from the implementation above.

There is also a stray double quote in your existing `doc_property` loop:

## 5. Which metadata is actually standardized?

This distinction is important given your interoperability goal.

| Metadata vocabulary           | Status                         |
|-------------------------------|--------------------------------|
| `<title>`                     | Native HTML                    |
| `lang`, `xml:lang`            | Native HTML/XML                |
| `author`                      | Native HTML                    |
| `description`                 | Native HTML                    |
| `keywords`                    | Native HTML                    |
| `generator`                   | Native HTML                    |
| `DC.*`                        | Dublin Core convention         |
| `DCTERMS.*`                   | DCMI Metadata Terms convention |
| `og:*`                        | Open Graph vocabulary          |
| `isbn`, `edition`, `subtitle` | Custom metadata names          |
| `translator`, `editor`, etc.  | Custom metadata names          |
| `amazon:asin`                 | Application-specific           |

The implementation is intended to produce well-formed XHTML using broadly recognizable metadata conventions. It is not guaranteed to pass strict modern HTML conformance validation because some extended metadata names and legacy DC-HTML link relations are not native HTML vocabulary. Arbitrary values supplied through `doc_meta` can also introduce duplicate singleton metadata elements, such as `description`.

I have not tested the code against your complete script or specific XHTML readers.

## 6. Relevant specifications

- [WHATWG HTML - Standard metadata names](https://html.spec.whatwg.org/multipage/semantics.html#standard-metadata-names)
- [WHATWG HTML - Other metadata names](https://html.spec.whatwg.org/multipage/semantics.html#other-metadata-names)
- [DCMI - Expressing Dublin Core metadata using HTML/XHTML meta and link elements](https://www.dublincore.org/specifications/dublin-core/dc-html/)
- [DCMI - Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)
- [Schema.org - Book](https://schema.org/Book)
- [Open Graph protocol](https://ogp.me/)

For your `hocr-to-epub-fxl` project, I would make **native HTML + Dublin Core the default**, retain custom metadata names where necessary to avoid losing information, and leave Schema.org JSON-LD or RDFa as an optional future extension.

## Prompt:

12/15/2026, 8:21:50 PM

# Selected text:

## Selection 1

Where an ordinary HTML equivalent exists, I would generate both the HTML and Dublin Core versions.

## My request:

> Where an ordinary HTML equivalent exists, I would generate both the HTML and Dublin Core versions.

no, this is too verbose for my taste, for example a lenghty book description would be encoded both in `<meta name="description" content="..."/>` and in `<meta name="DC.description" content="..."/>` which is just a waste of space... in this example, i would keep only the `<meta name="description" content="..."/>` tag, because this is a "core HTML" tag, and Dublin Core is just an extension

## Response:

12/15/2026, 8:21:51 PM

Agreed. A cleaner approach is to use **native HTML metadata wherever possible, and Dublin Core only as a fallback**. There is no need to duplicate values solely to support multiple vocabularies.

I would use this order of preference:

1.  Native HTML elements and metadata names.
2.  Dublin Core and DCMI Metadata Terms where HTML has no equivalent.
3.  Custom metadata names where neither provides an appropriate equivalent.

## Revised metadata mapping

| Argument           | XHTML representation           |
|--------------------|--------------------------------|
| `doc_title`        | `<title>`                      |
| `doc_subtitle`     | `subtitle`                     |
| `doc_subject`      | `DC.subject`                   |
| `doc_description`  | `description`                  |
| `doc_creator`      | `DC.creator`                   |
| `doc_author`       | `author`                       |
| `doc_contributor`  | `DC.contributor`               |
| `doc_translator`   | `translator`                   |
| `doc_editor`       | `editor`                       |
| `doc_illustrator`  | `illustrator`                  |
| `doc_photographer` | `photographer`                 |
| `doc_introducer`   | `introducer`                   |
| `doc_language`     | `<html lang="…" xml:lang="…">` |
| `doc_isbn`         | `DC.identifier` (ISBN URN)     |
| `doc_identifier`   | `DC.identifier`                |
| `doc_asin`         | `amazon:asin`                  |
| `doc_publisher`    | `DC.publisher`                 |
| `doc_modified`     | `DCTERMS.modified`             |
| `doc_date`         | `DC.date`                      |
| `doc_edition`      | `edition`                      |
| `doc_extent`       | `DCTERMS.extent`               |
| `doc_rights`       | `DC.rights`                    |
| `doc_cover_image`  | `og:image`                     |
| Software name      | `generator`                    |

I would keep `DC.subject` rather than `keywords`, since a subject is not necessarily a comma-separated list of keywords.

## Revised Python code

``` python
from xml.sax.saxutils import escape

def escape_attr(value):
    return escape(str(value), {
        '"': "&quot;",
        "\t": "&#9;",
        "\n": "&#10;",
        "\r": "&#13;",
    })

def generate_xhtml_metadata(args, cover_href=None):
    lines = []

    def meta(name, value):
        if value is not None and value != "":
            lines.append(
                f'<meta name="{escape_attr(name)}" '
                f'content="{escape_attr(value)}"/>'
            )

    # Title
    lines.append(f"<title>{escape(args.doc_title or '')}</title>")

    # Dublin Core vocabulary declarations
    lines.append(
        '<link rel="schema.DC" '
        'href="http://purl.org/dc/elements/1.1/"/>'
    )
    lines.append(
        '<link rel="schema.DCTERMS" '
        'href="http://purl.org/dc/terms/"/>'
    )

    # Bibliographic metadata
    meta("subtitle", args.doc_subtitle)
    meta("DC.subject", args.doc_subject)
    meta("description", args.doc_description)

    # Creators and contributors
    creators = {
        "DC.creator": args.doc_creator,
        "author": args.doc_author,
        "DC.contributor": args.doc_contributor,
        "translator": args.doc_translator,
        "editor": args.doc_editor,
        "illustrator": args.doc_illustrator,
        "photographer": args.doc_photographer,
        "introducer": args.doc_introducer,
    }

    for name, vals in creators.items():
        for creator in (vals or []):
            meta(name, creator)

    # Language is set on the <html> element

    # Identifiers
    if args.doc_isbn:
        meta("DC.identifier", f"urn:isbn:{args.doc_isbn}")
    elif args.doc_identifier:
        meta("DC.identifier", args.doc_identifier)

    meta("amazon:asin", args.doc_asin)

    # Publication metadata
    meta("DC.publisher", args.doc_publisher)

    if args.doc_modified:
        meta("DCTERMS.modified", to_utc_string(args.doc_modified))

    meta("DC.date", args.doc_date)
    meta("edition", args.doc_edition)
    meta("DCTERMS.extent", args.doc_extent)
    meta("DC.rights", args.doc_rights)

    # Cover image
    if cover_href:
        lines.append(
            f'<meta property="og:image" '
            f'content="{escape_attr(cover_href)}"/>'
        )

    # Extra Dublin Core metadata
    dc_to_html = {
        "title": None,  # Already represented by <title>
        "description": "description",
        "language": None,  # Already represented by <html>
    }

    for tag in (args.doc_dc or []):
        key, val = tag.split("=", 1)
        name = dc_to_html.get(key, f"DC.{key}")
        if name is not None:
            meta(name, val)

    # Extra EPUB property metadata
    for tag in (args.doc_property or []):
        key, val = tag.split("=", 1)

        if key == "dcterms:edition":
            key = "edition"
        elif key.startswith("dcterms:"):
            key = "DCTERMS." + key.split(":", 1)[1]
        elif key.startswith("dc:"):
            key = dc_to_html.get(
                key.split(":", 1)[1],
                "DC." + key.split(":", 1)[1],
            )

        if key is not None:
            meta(key, val)

    # Extra metadata
    for tag in (args.doc_meta or []):
        key, val = tag.split("=", 1)
        meta(key, val)

    # Generator
    meta("generator", "hocr-to-epub-fxl")

    return "\n".join(lines) + "\n"
```

## Result for your example

Much more compact, and every metadata element serves a distinct purpose.

## A few deliberate decisions

- **`subtitle`** is a custom metadata name, but it is semantically more accurate than `DCTERMS.alternative`.
- **`DC.identifier`** already contains the ISBN as a URN, so a separate `isbn` element is unnecessary.
- **`DC.creator`** remains distinct from `author`, since a creator is not necessarily an author.
- **`DC.language`** is omitted because the document language is already declared on the root element.
- **`DC.type`** is omitted because you did not explicitly supply a resource type.

The code avoids automatic duplication between HTML and Dublin Core. It does not enforce deduplication of manually supplied extra metadata, and extra `dc:title` and `dc:language` values are intentionally skipped in favor of the main arguments. The custom metadata names and legacy Dublin Core link relations also retain the conformance caveats mentioned earlier.

## Prompt:

12/15/2026, 8:33:51 PM

ok, how should i specify the "content type" of `<meta name="description" content="..."/>`? for example, i want to specify "this content is a markdown document". maybe something like a `data-content-type="text/markdown"` attribute on the meta tag?

## Response:

12/15/2026, 8:33:52 PM

Yes, `data-content-type="text/markdown"` is a perfectly reasonable solution for your use case:

HTML does not define a standard attribute for specifying the MIME type of a `<meta>` element's `content` value. However, custom `data-*` attributes are valid global HTML attributes, including on `<meta>` elements.

## Possible approaches

| Approach | Valid HTML | Meaning |
|----|----|----|
| `data-content-type="text/markdown"` | Yes | Custom MIME type declaration |
| `data-format="text/markdown"` | Yes | Custom format declaration |
| `type="text/markdown"` | No | `type` is not supported on `<meta>` |
| `content-type="text/markdown"` | No | Not a defined attribute |
| `scheme="text/markdown"` | No (obsolete) | Legacy HTML metadata attribute |

I would choose **`data-content-type`**, because it explicitly describes the media type of the `content` attribute rather than the element itself.

## Markdown with multiple lines

Since you are generating XHTML, remember that XML parsers normalize literal whitespace in attribute values. Encode newlines using character references to preserve the original Markdown structure:

Your existing `escape_attr()` helper already handles this correctly.

## Updated Python helper

You could extend the `meta()` helper from the previous code with an optional `content_type` argument:

Usage:

This also allows you to distinguish other formats:

These are alternative representations, not tags to include simultaneously.

## Interoperability caveat

Generic HTML readers will ignore `data-content-type` and interpret the description as plain text. They may therefore display the raw Markdown syntax. Your own applications, however, can detect the attribute and render the Markdown accordingly.

There is no widely supported standard for rich-text HTML description metadata.

Given your preference for compact, non-redundant metadata, I would adopt the following convention:

- No `data-content-type` attribute: implicitly `text/plain`.
- `data-content-type="text/markdown"`: Markdown.
- `data-content-type="text/html"`: HTML fragment.

This keeps plain-text metadata compact while allowing richer formats without duplicating content.

**Relevant specifications:** [HTML custom data attributes](https://html.spec.whatwg.org/multipage/dom.html#custom-data-attribute) · [RFC 7763 - The text/markdown media type](https://www.rfc-editor.org/rfc/rfc7763).

## Prompt:

12/15/2026, 8:42:56 PM

# Selected text:

## Selection 1

Since you are generating XHTML, remember that XML parsers normalize literal whitespace in attribute values. Encode newlines using character references to preserve the original Markdown structure:

## My request:

> Since you are generating XHTML, remember that XML parsers normalize literal whitespace in attribute values. Encode newlines using character references to preserve the original Markdown structure:

what?! how is this legal?? why should an XML parser normalize literal whitespace in attribute values? escaping whitespace produces super-ugly XML code, at least super-ugly for human eyes... for simplicity (and beauty) can i just assume that the XML parser will not "normalize literal whitespace in attribute values"? for example in python, how can i tell the XML parser to not "normalize literal whitespace in attribute values"?

## Response:

12/15/2026, 8:42:59 PM

> **Searched ⁨[www.w3.org⁩](http://www.w3.org⁩)**
>
> Worked for a few seconds

Yes, this is a rather counterintuitive feature of XML, especially when you care about human-readable source code.

Unfortunately, **attribute whitespace normalization is mandatory in XML.** It is not an optional feature of individual XML parsers.

You cannot safely assume that an XML parser will preserve literal newlines, tabs or carriage returns inside attribute values. A conforming XML parser is required to replace them with spaces, even if the attribute is declared as `CDATA`.

## 1. What exactly gets normalized?

Consider this perfectly well-formed XML:

An XML parser will return the following attribute value:

Notice that the newlines are replaced with spaces, but consecutive spaces are preserved for CDATA attributes.

| XML source    | Parsed attribute value |
|---------------|------------------------|
| Literal space | Space                  |
| Literal tab   | Space                  |
| Literal LF    | Space                  |
| Literal CR    | Space                  |
| Literal CRLF  | One space              |
| `&#10;`       | LF                     |
| `&#13;`       | CR                     |
| `&#9;`        | Tab                    |

The distinction between literal whitespace and character references is intentional in the XML specification.

## 2. Why does XML do this?

This behavior is explicitly specified in [XML 1.0, section 3.3.3 - Attribute-Value Normalization](https://www.w3.org/TR/xml/#AVNormalize).

It originates from XML's SGML heritage and the distinction between markup attributes and textual element content. XML was designed to allow attributes to be formatted across multiple lines without making those line breaks part of the resulting data.

The unfortunate consequence is that attributes are not transparent containers for arbitrary multiline text.

## 3. Can Python disable this behavior?

No, not with the usual XML parsers.

You can reproduce the behavior yourself:

Expected output:

None of the following XML parsers provides a standard option to disable attribute-value normalization:

| Python parser             | Can disable normalization? |
|---------------------------|----------------------------|
| `xml.etree.ElementTree`   | No                         |
| `xml.dom.minidom`         | No                         |
| `xml.sax`                 | No                         |
| `xml.parsers.expat`       | No                         |
| `lxml.etree.XMLParser`    | No                         |
| BeautifulSoup in XML mode | No                         |

Even the following will **not** help:

`xml:space="preserve"` does not override attribute-value normalization.

Similarly, these `lxml` options are unrelated to attribute normalization:

## 4. Interestingly, HTML does not have this problem

Unlike XML, the HTML parsing algorithm preserves literal LF characters and tabs inside quoted attribute values.

Consequently, you could use an HTML parser instead:

Expected output:

Or using Python's standard library:

``` python
from html.parser import HTMLParser

class MetadataParser(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            print(repr(dict(attrs).get("content")))

MetadataParser().feed('''<meta content="Hello
World"/>''')
```

Output:

However, switching to HTML parsing means giving up XML parsing semantics, including proper XML namespace handling and XML well-formedness checking.

For your XHTML project, I would not switch parsers solely for this reason.

## 5. A more beautiful solution: use element content

If human-readable multiline source code is important, XML element content is much better suited to storing Markdown than attributes.

For example, you could use an HTML data block:

This is:

- Well-formed XHTML.
- Human-readable.
- Non-executable.
- Capable of preserving line breaks and indentation.
- Free from most XML escaping requirements.
- Non-redundant.

Extracting the Markdown is straightforward:

The disadvantage is that generic HTML readers will not recognize this as standard description metadata.

Also, XML still normalizes literal CRLF and CR line endings to LF in element content, but this should not be a problem for Markdown.

## 6. Comparison

| Feature | `<meta content="…"/>` | `<script type="text/markdown">` |
|----|:--:|:--:|
| Standard description metadata | Yes | No |
| Literal multiline text | No | Yes |
| Preserves Markdown formatting | With escaping | Yes |
| Human-readable source | Poor for long text | Excellent |
| Conforming XHTML | Yes | Yes |
| Requires custom extraction | No | Yes |
| Avoids duplication | Yes | Yes |

## 7. What I would do in your project

Given your priorities of compactness, interoperability and human-readable XHTML, there are three reasonable choices.

**Option A - prioritize interoperability:**

**Option B - prioritize source readability:**

**Option C - use a separate Markdown file:**

The last option uses a standard HTML link relation, although its identification as book-description metadata is a custom convention.

Personally, I would use option A for short descriptions and option B for lengthy Markdown documents, accepting that option B requires a custom reader.

The fundamental rule is: **XML attributes are best suited to short scalar values; XML element content is best suited to multiline textual data.** Unfortunately, the design of HTML's `<meta>` element forces you to use attributes even when element content would be considerably more convenient.

## Prompt:

12/15/2026, 9:42:35 PM

are these correct descriptions of the two date values?

    <!-- DCTERMS.modified: when was this file generated -->
    <meta name="DCTERMS.modified" content="2026-12-14T08:49:16Z"/>

    <!-- DC.date: when was this document created -->
    <meta name="DC.date" content="2026-06-19"/>

here, the book was released on 2026-06-19, and the digital copy (ebook, scan) of this book was generated on 2026-12-14

## Response:

12/15/2026, 9:42:36 PM

Almost. Your values are reasonable, but the descriptions are not quite semantically accurate according to the Dublin Core vocabulary.

| Metadata name | Official meaning |
|----|----|
| `DC.date` | A date associated with an event in the lifecycle of the resource. |
| `DCTERMS.created` | Date of creation of the resource. |
| `DCTERMS.modified` | Date on which the resource was changed. |
| `DCTERMS.issued` | Date of formal issuance (e.g., publication) of the resource. |

Since you know precisely what each date represents, I would use the more specific `DCTERMS` terms instead of the generic `DC.date`.

## Recommended XHTML metadata

If you subsequently modify the XHTML file, you could additionally specify:

## Distinction between the three dates

- **`issued`** - When was the book published?
- **`created`** - When was this digital copy created?
- **`modified`** - When was this digital copy last modified?

Strictly speaking, Dublin Core describes the resource itself, so using `issued` for the original book and `created` for its digital reproduction mixes two related resources. However, for your practical book-digitization workflow, this is a useful and understandable convention.

## Important difference for EPUB

EPUB 3 requires `dcterms:modified` in its package metadata. It represents the last modification of the EPUB publication.

Therefore, when initially generating an EPUB, using the generation timestamp as `dcterms:modified` is appropriate. For standalone XHTML, however, you are free to use `DCTERMS.created` instead.

**My recommendation:** use `DCTERMS.issued` for the original publication date and `DCTERMS.created` for the digitization timestamp. Only add `DCTERMS.modified` when a subsequent modification occurs, avoiding unnecessary duplication.

Official definitions: [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/).

------------------------------------------------------------------------

Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)
