# PDF to Kindle Book MVP

A Streamlit application that extracts selectable text from a PDF, creates a source-grounded nonfiction manuscript with Groq, and exports a Kindle-compatible EPUB plus a basic JPG cover.

## Important scope and limitations

- This MVP prepares a manuscript and files. It does **not** automatically publish to Amazon KDP.
- KDP submission is completed by the user in the official KDP dashboard. Review the book, rights, metadata, pricing, preview, and all declarations before submitting.
- No public KDP publishing API is assumed.
- Scanned PDFs are not supported (OCR is not included).
- The generated manuscript is AI-assisted and must be checked for accuracy, copyright, privacy, and completeness.
- Only upload material you own or have permission to adapt and publish. Do not publish copyrighted source material without the necessary rights.

## Setup

Python 3.10+ recommended.

```bash
uv sync
cp .env.example .env
```

Add your Groq key to `.env`:

```env
GROQ_API_KEY=your_actual_key
GROQ_MODEL=llama-3.3-70b-versatile
```

Run:

```bash
uv run streamlit run app.py
```

If you are not using `uv`, install dependencies with `pip install -r requirements.txt` and run `streamlit run app.py`.

## Workflow

1. Upload a text-based PDF (maximum 30 MB).
2. Enter book title and author.
3. Generate a draft.
4. Review and edit the Markdown manuscript.
5. Create and download the EPUB and JPG cover.
6. Open your KDP Bookshelf, create a Kindle eBook, enter accurate metadata, upload the EPUB and cover, preview, complete required account/tax/payment steps, and submit only after reviewing all details.

## Assessment demo checklist

- Show PDF upload and extraction preview.
- Generate a manuscript and show the review/edit step.
- Export EPUB and cover.
- Open the EPUB in an EPUB reader or KDP previewer.
- Demonstrate the KDP upload/submission steps manually; do not claim the app publishes automatically.
- Explain that Amazon's review time is outside the 120-minute build/submission workflow.

## Cost

The app uses a Groq API key supplied by the operator. API usage may be subject to the account's current model limits and pricing. Streamlit can run locally at no hosting cost. Check current provider terms before deployment.
