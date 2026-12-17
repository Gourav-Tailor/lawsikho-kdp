from pathlib import Path
import re
from ebooklib import epub


def _markdown_to_html(markdown_text: str) -> str:
    """Small dependency-free Markdown subset for headings and paragraphs."""
    lines = markdown_text.splitlines()
    html, paragraph = [], []

    def flush():
        if paragraph:
            text = " ".join(paragraph).strip()
            html.append(f"<p>{_escape(text)}</p>")
            paragraph.clear()

    for raw in lines:
        line = raw.strip()
        if not line:
            flush()
        elif line.startswith("#"):
            flush()
            level = min(len(line) - len(line.lstrip("#")), 6)
            content = _escape(line[level:].strip())
            html.append(f"<h{level}>{content}</h{level}>")
        elif line.startswith(("- ", "* ")):
            flush()
            html.append(f"<p>• {_escape(line[2:])}</p>")
        else:
            paragraph.append(line)
    flush()
    return "\n".join(html)


def _escape(value: str) -> str:
    return (value.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def create_epub(title: str, author: str, markdown_text: str, language: str,
                cover_path: str | Path, output_path: str | Path) -> Path:
    book = epub.EpubBook()
    book.set_identifier("pdf-to-kindle-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-"))
    book.set_title(title)
    book.set_language(language or "en")
    book.add_author(author)

    cover = Path(cover_path)
    if cover.exists():
        book.set_cover("cover.jpg", cover.read_bytes())

    chapter = epub.EpubHtml(title="Book", file_name="content.xhtml", lang=language or "en")
    chapter.content = (
        "<html><head><title>" + _escape(title) +
        "</title></head><body><h1>" + _escape(title) +
        "</h1><p>By " + _escape(author) + "</p>" +
        _markdown_to_html(markdown_text) + "</body></html>"
    )
    book.add_item(chapter)
    book.toc = (epub.Link("content.xhtml", "Book", "book"),)
    book.spine = ["nav", chapter]
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    epub.write_epub(str(output), book)
    return output
