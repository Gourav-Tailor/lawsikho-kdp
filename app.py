import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from services.pdf_extractor import extract_pdf
from services.book_writer import generate_book
from services.epub_generator import create_epub
from services.cover_generator import create_cover

load_dotenv()
st.set_page_config(page_title="PDF to Kindle Book", page_icon="📚", layout="wide")
st.title("📚 PDF → Kindle Book")
st.caption("Turn a source PDF into an edited, Kindle-ready EPUB. Review all generated content before submitting it to KDP.")

api_key = os.getenv("GROQ_API_KEY", "")
if not api_key:
    st.warning("Add GROQ_API_KEY to your .env file, then restart the app.")

uploaded = st.file_uploader("Upload source PDF", type=["pdf"])
col1, col2 = st.columns(2)
with col1:
    book_title = st.text_input("Book title", placeholder="Enter a clear, accurate title")
    author = st.text_input("Author name", placeholder="Author")
with col2:
    language = st.text_input("Language", value="English")
    model = st.text_input("Groq model", value="openai/gpt-oss-120b")

instructions = st.text_area(
    "Editorial instructions",
    value="Create a clear, well-structured nonfiction book. Preserve the source's meaning, do not invent facts, and flag gaps rather than guessing.",
    height=100,
)

if "book" not in st.session_state:
    st.session_state.book = None
if "source_text" not in st.session_state:
    st.session_state.source_text = ""

if uploaded:
    if uploaded.size > 30 * 1024 * 1024:
        st.error("PDF is larger than 30 MB. Please upload a smaller file.")
    else:
        with st.spinner("Extracting PDF text..."):
            try:
                result = extract_pdf(uploaded.getvalue())
                st.session_state.source_text = result["text"]
                st.success(f"Extracted text from {result['page_count']} pages.")
                with st.expander("Preview extracted text"):
                    st.text(result["text"][:6000])
            except Exception as exc:
                st.error(str(exc))

if st.button("Generate Kindle book", type="primary", disabled=not (uploaded and api_key and book_title.strip() and author.strip())):
    try:
        with st.spinner("Generating book with Groq. This may take a few minutes..."):
            book = generate_book(
                text=st.session_state.source_text,
                title=book_title.strip(),
                author=author.strip(),
                language=language.strip() or "English",
                instructions=instructions,
                api_key=api_key,
                model=model.strip(),
            )
            st.session_state.book = book
        st.success("Draft generated. Review it before creating the EPUB.")
    except Exception as exc:
        st.error(f"Book generation failed: {exc}")

book = st.session_state.book
if book:
    st.subheader("Review generated manuscript")
    st.write(f"**{book['title']}** — {book['author']}")
    edited = st.text_area("Manuscript (Markdown)", value=book["markdown"], height=420)
    if st.button("Create EPUB and cover"):
        try:
            with st.spinner("Building EPUB and cover..."):
                out = Path("output")
                out.mkdir(exist_ok=True)
                cover_path = out / "cover.jpg"
                epub_path = out / "kindle_book.epub"
                create_cover(book["title"], book["author"], cover_path)
                create_epub(
                    title=book["title"],
                    author=book["author"],
                    markdown_text=edited,
                    language=language.strip() or "en",
                    cover_path=cover_path,
                    output_path=epub_path,
                )
            st.success("Files created. Download them below, then upload through your KDP Bookshelf.")
            st.download_button("Download Kindle EPUB", epub_path.read_bytes(), file_name="kindle_book.epub", mime="application/epub+zip")
            st.download_button("Download cover JPG", cover_path.read_bytes(), file_name="cover.jpg", mime="image/jpeg")
            st.info("KDP submission is a separate step: verify rights, metadata, preview the EPUB in KDP, complete required tax/payment details, and click Publish only after your review.")
        except Exception as exc:
            st.error(f"EPUB generation failed: {exc}")

st.divider()
st.caption("This tool prepares files; it does not log into Amazon, bypass KDP checks, or publish automatically.")
