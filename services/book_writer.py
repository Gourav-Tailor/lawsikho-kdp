from groq import Groq


def _chunks(text: str, max_chars: int = 18000) -> list[str]:
    """Split source at paragraph boundaries to keep requests manageable."""
    paragraphs = text.splitlines()
    chunks, current = [], ""
    for paragraph in paragraphs:
        piece = paragraph + "\n"
        if len(current) + len(piece) > max_chars and current:
            chunks.append(current.strip())
            current = ""
        current += piece
    if current.strip():
        chunks.append(current.strip())
    return chunks


def generate_book(text: str, title: str, author: str, language: str,
                  instructions: str, api_key: str, model: str) -> dict:
    if not text.strip():
        raise ValueError("No source text supplied.")

    client = Groq(api_key=api_key)
    source_chunks = _chunks(text)
    summaries = []

    # Summarize source chunks first, preserving source-grounded facts.
    for i, chunk in enumerate(source_chunks, start=1):
        response = client.chat.completions.create(
            model=model,
            temperature=0.2,
            max_tokens=1800,
            messages=[
                {"role": "system", "content": (
                    f"You are an accurate nonfiction editor. Work in {language}. "
                    "Summarize only information present in the source. Do not invent facts, "
                    "citations, quotations, statistics, or examples. Preserve important caveats."
                )},
                {"role": "user", "content": f"Source segment {i}/{len(source_chunks)}:\n\n{chunk}\n\nCreate a structured, detailed summary."},
            ],
        )
        summaries.append(response.choices[0].message.content or "")

    combined = "\n\n".join(f"## Source segment {i}\n{s}" for i, s in enumerate(summaries, 1))
    # Keep final context bounded for a single manuscript-generation call.
    combined = combined[:50000]

    response = client.chat.completions.create(
        model=model,
        temperature=0.3,
        max_tokens=7000,
        messages=[
            {"role": "system", "content": (
                f"You are a professional nonfiction book editor. Write in {language}. "
                "Use only the supplied source summaries. Do not fabricate facts or claim that "
                "the book is independently researched. If the source is insufficient, state the "
                "limitation. Output Markdown with a title, a short copyright/rights placeholder, "
                "table of contents, introduction, logically ordered chapters, conclusion, and "
                "a source note. Avoid repetitive filler."
            )},
            {"role": "user", "content": (
                f"Book title: {title}\nAuthor: {author}\nEditorial instructions: {instructions}\n\n"
                f"Source-grounded notes:\n{combined}\n\nCreate a coherent book manuscript."
            )},
        ],
    )
    markdown = response.choices[0].message.content or ""
    if len(markdown.strip()) < 500:
        raise RuntimeError("The model returned an unusually short manuscript. Try again or use a smaller PDF.")
    return {"title": title, "author": author, "markdown": markdown}
