# Fix Print Layout

**User:** Anonymous  
**Created:** 2026/12/5 10:09:38  
**Updated:** 2026/12/5 10:16:15  
**Exported:** 2026/12/5 10:47:34  
**Link:** [<https://chatgpt.com/c/6b13d4d2-3ff4-83ed-b190-c7fa81d1700b>](https://chatgpt.com/c/6b13d4d2-3ff4-83ed-b190-c7fa81d1700b)

## Prompt:

12/5/2026, 10:13:42 AM

help me fix the print layout of this XHTML code:

``` xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">
<head>
<title>Die Insider, Band 2</title>
<meta name="generator" content="hocr-to-epub-fxl" />
<link rel="canonical" href="https://milahu.github.io/gary-allen-die-insider-band-2-1998/OEBPS/allpages.xhtml"/>
<style type="text/css">
@media print {
  @page {
    size: A5 portrait;
    margin: 1cm;
  }
  body {
    font-size: 10pt;
  }
  div.page {
    break-after: page;
  }
  /* "end of page" breaks cause page overflows in print layout */
  eop, span.eop {
    display: none;
  }
}
</style>
</head>
<body>
<!-- 001.xhtml-->
<div class="page" id="page-001">
<!-- <br/><br/> -->
<span class="eop"><br/><br/></span>
</div>
<!-- 002.xhtml-->
<div class="page" id="page-002">
<!-- <br/><br/> -->
<span class="eop"><br/><br/></span>
</div>
<!-- 003.xhtml-->
<div class="page" id="page-003">

<div class="p">
DIE ALLEN<br/>
INSIDER<br/><br/>
</div>
<div class="p">
BAUMEISTER DER „NEUEN WELT-ORDNUNG*<br/><br/>
</div>
<div class="p">
Band 2<br/><br/><br/><br/>
</div>
</div>
<!-- 004.xhtml-->
```

there are three conflicting ideas here:

1.  at the end of each page, i have two extra "end of page" linebreaks, so when i select and copy some text to the clipboard, the clipboard text has three empty lines between consecutive pages, which is a useful plain-text representation of a page break
2.  for the print layout, i want to remove these extra "end of page" linebreaks, because they add extra vertical space at the end of each line, which can cause "page overflows" in the print layout (a page can be followed by an empty page, because the page was too high to fit on a single page)
3.  the CSS style `break-after: page;` fails on multiple empty elements. in my example XHTML code, pages 1 2 are empty, they only contain the extra "end of page" linebreaks `<span class="eop"><br/><br/></span>` but these are removed for the print layout (to avoid page overflows)

the simplest solution for this problem would be to find a way to tell CSS "yes i really really really want `break-after: page;` for this element, even if this is an empty element, and even if the previous or next element is an empty element...." in other words, CSS should not "collapse" these empty page elements (a related concept is the "collapsing of whitespace in HTML tables")

## Response:

12/5/2026, 10:13:42 AM

The simplest solution is to give each `div.page` a **nonzero minimum height in the print layout**. This prevents consecutive empty page elements from occupying the same vertical position, while adding no extra height to pages that already contain text.

The important addition is simply:

Unlike `padding`, `margin` or an extra linebreak, `min-height` does not increase the height of an element whose content already exceeds that minimum.

This addresses all three of your requirements:

- **Screen layout and clipboard:** The extra linebreaks are preserved.
- **Print layout:** The extra linebreaks are removed, avoiding unnecessary vertical space.
- **Empty pages:** Each page has a nonzero height, giving the browser distinct positions at which to insert forced page breaks.

## Why this works

Without `min-height`, your print layout effectively becomes:

<card gap={2}>
  <svg viewBox="0 0 320 158" width="100%">
    <rect x="12" y="12" width="296" height="134" rx="4" fill="none" stroke="currentColor" strokeOpacity=".25"/>
    <path d="M24 42 H296" stroke="#dc6666" strokeWidth="2" strokeDasharray="5 3"/>
    <text x="30" y="31" fontSize="11" fill="currentColor">page-001 and page-002 (zero height)</text>
    <rect x="24" y="43" width="272" height="90" fill="#888888" fillOpacity=".08" stroke="currentColor" strokeOpacity=".4"/>
    <text x="160" y="82" fontSize="13" fill="currentColor" textAnchor="middle">page-003</text>
    <text x="160" y="101" fontSize="11" fill="currentColor" textAnchor="middle">Text content</text>
  </svg>
  <caption>Without min-height: consecutive empty elements have coincident boundaries.</caption>
  <divider/>
  <svg viewBox="0 0 320 180" width="100%">
    <rect x="24" y="12" width="272" height="28" fill="#888888" fillOpacity=".08" stroke="currentColor" strokeOpacity=".4"/>
    <text x="160" y="30" fontSize="11" fill="currentColor" textAnchor="middle">page-001</text>
    <path d="M24 40 H296" stroke="#16a34a" strokeWidth="2" strokeDasharray="5 3"/>
    <rect x="24" y="40" width="272" height="28" fill="#888888" fillOpacity=".08" stroke="currentColor" strokeOpacity=".4"/>
    <text x="160" y="58" fontSize="11" fill="currentColor" textAnchor="middle">page-002</text>
    <path d="M24 68 H296" stroke="#16a34a" strokeWidth="2" strokeDasharray="5 3"/>
    <rect x="24" y="68" width="272" height="98" fill="#888888" fillOpacity=".08" stroke="currentColor" strokeOpacity=".4"/>
    <text x="160" y="111" fontSize="13" fill="currentColor" textAnchor="middle">page-003</text>
    <text x="160" y="130" fontSize="11" fill="currentColor" textAnchor="middle">Text content</text>
  </svg>
  <caption>With min-height: distinct break positions. Minimum heights exaggerated for illustration.</caption>
</card>

CSS does not have a dedicated property such as `break-after: always-even-if-empty`. The issue is related to CSS fragmentation and zero-height boxes, rather than whitespace collapsing.

## Alternative: preserve the empty span with zero-sized text

Another approach would be to retain the end-of-page spans in the print layout but remove their typographic height:

However, this alone does not reliably solve the problem of consecutive zero-height pages.

## Recommended final CSS

I would also exclude the last page from the forced page-break rule and reset the default body margin:

This assumes all page elements are direct siblings and the final page is the last child of the body.

I haven't tested this in your specific browser's print engine, so browser-specific fragmentation behavior may still differ. Nevertheless, `min-height: 1px` is the first solution I would try: it requires no XHTML modifications, no JavaScript, no generated content, and no additional vertical space on nonempty pages.

------------------------------------------------------------------------

Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)
