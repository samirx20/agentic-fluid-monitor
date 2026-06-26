import sys
import os
import fitz  # pymupdf

def extract_page_text_with_links(page):
    """Extract text from page, converting linked text to markdown links."""
    blocks = page.get_text("dict")["blocks"]
    link_rects = []
    for link in page.get_links():
        if link["kind"] == 2:  # URI link
            rect = fitz.Rect(link["from"])
            link_rects.append((rect, link["uri"]))

    lines_by_y = {}
    for block in blocks:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            y = round(line["bbox"][1], 1)
            spans = []
            for span in line["spans"]:
                spans.append((span["bbox"], span["text"]))
            if y not in lines_by_y:
                lines_by_y[y] = []
            lines_by_y[y].extend(spans)

    def get_url_for_span(span_rect, span_text):
        """Find the best URL for a span, preferring exact text matches."""
        candidates = []
        for link_rect, url in link_rects:
            if span_rect.intersects(link_rect):
                # Score based on how much the span is covered by the link
                overlap = span_rect & link_rect
                span_area = span_rect.width * span_rect.height
                overlap_area = overlap.width * overlap.height
                coverage = overlap_area / span_area if span_area > 0 else 0
                candidates.append((coverage, url))
        if candidates:
            candidates.sort(key=lambda x: -x[0])
            return candidates[0][1]
        return None

    result_lines = []
    for y in sorted(lines_by_y.keys()):
        spans = lines_by_y[y]
        line_parts = []
        current_url = None
        current_text = ""

        for bbox, text in spans:
            span_rect = fitz.Rect(bbox)
            url = get_url_for_span(span_rect, text)

            if url == current_url and current_url is not None:
                current_text += text
            else:
                if current_text:
                    if current_url:
                        line_parts.append(f"[{current_text}]({current_url})")
                    else:
                        line_parts.append(current_text)
                current_url = url
                current_text = text

        if current_text:
            if current_url:
                line_parts.append(f"[{current_text}]({current_url})")
            else:
                line_parts.append(current_text)

        result_lines.append(''.join(line_parts).rstrip())
    return result_lines

def pdf_to_markdown(pdf_path, output_path=None):
    if output_path is None:
        output_path = os.path.splitext(pdf_path)[0] + ".md"

    doc = fitz.open(pdf_path)
    markdown = []

    for i, page in enumerate(doc):
        lines = extract_page_text_with_links(page)
        for line in lines:
            if not line:
                markdown.append("")
                continue
            stripped = line.strip()
            if stripped.isupper() and len(stripped) < 80:
                markdown.append(f"## {stripped.title()}")
            elif stripped.endswith(':') and len(stripped) < 80 and '[' not in stripped:
                markdown.append(f"### {stripped[:-1]}")
            else:
                markdown.append(stripped)
        if i < len(doc) - 1:
            markdown.append("\n---\n")

    doc.close()

    md_content = '\n'.join(markdown)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md_content)

    print(f"Markdown saved to: {output_path}")
    return md_content

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pdf_to_markdown.py <input.pdf> [output.md]")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    pdf_to_markdown(pdf_path, output_path)
