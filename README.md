# Kim Su Hwan — Personal Website

Live website: https://pepeking67.github.io

## Structure
- `src/`: homepage HTML, CSS, JavaScript, and assets.
- `content/notes/`: Markdown notes and their metadata index.
- `docs/`: generated site published by GitHub Pages from `main`.

## Update the website
1. Edit source files or add Markdown notes.
2. Run `python -m pip install -r requirements.txt` and `npm ci`.
3. Run `python build.py` to regenerate `docs/`.
4. Commit both source and generated files. GitHub Pages updates automatically after changes reach `main`.

## Add a note
Add a Markdown file under `content/notes/` and an entry to `content/notes/index.json`:
```json
[{"slug":"my-note","title":"My Note","date":"2026-10-17","category":"Mathematics","summary":"A short description.","file":"my-note.md"}]
```
Supported categories: Paper Reviews, Mathematics, Computer Science, Coding, Miscellaneous. Notes are read inside the website. Equations are rendered at build time with self-hosted KaTeX. Imported Notion Markdown is kept verbatim in `content/notes/`; the builder converts only presentation syntax and uses `content/notion-assets.json` to resolve original image and attachment references. The import date is not a paper reading date.

## Local preview
Run `python -m http.server 8000 --directory docs` after building.

## Hosting
GitHub Pages: Deploy from a branch → `main` → `/docs`. No backend, credentials, or paid hosting is needed.

## Adding study notes

All categories share the standalone reading page with the table of contents on the right (above the article on smaller screens). Keep the imported Markdown body unchanged in `content/notes/`, and add its title, category, topic, slug, file, and sourceId to `content/notes/index.json`. Course notes use the course name followed by `(1)`, `(2)`, etc.; the summary identifies the source section. Counts, title sorting, and 5-entry pagination update from this index.

Study-note pages also have static Previous / Next links at the end of the article. They follow the full category (for example, all Paper Reviews or all Mathematics), independent of field filters and the five-entry list pages. The homepage and builder share the English, case-insensitive, natural title comparator in `src/note-order.js`. The first and last notes show only the available direction; a category with one note has no navigation links. Rebuild after adding or renaming notes. Check ordering with `node --test tests/note_navigation.test.cjs`.

Notion callouts and proofs are converted only for presentation. Course images retain their original bytes in local image packs under `src/assets/notes/`; `content/notion-assets.json` and `content/image-dimensions.json` connect stable references to those images. The reader loads image packs as they approach the viewport. Never commit temporary signed Notion URLs or modify the Notion source while importing.

For newly imported Notion pages, set `sourceFormat` to `notion` in the metadata. The builder adds Markdown list boundaries for display without changing the stored source body.

For the current Notion export syntax (ordinary `$...$` math and `<toggle>` / `<image>` blocks), use `sourceFormat: "notion-v2"`. Keep the fetched body verbatim. Set `internalNoteLinks: true` on new imports so links to Notion pages already represented by a `sourceId` open their local site notes instead.

To enable equation previews, review the prose references in context and add their labels to `equationReferenceLabels` (for example, `["1", "4", "i"]`). The builder validates the corresponding block `\tag{...}` labels and turns reviewed parenthesized references in body prose into inline controls. Headings and toggle titles stay plain. Clicking opens only the equation, without navigation; Escape or an outside click closes it. Do not enable labels based only on a number match when the prose refers to another paper or an ordinary numbered item. Run `python -m unittest discover -s tests` when changing this importer.

## Experience pages
Madcamp week pages live in `content/experiences/` with their own metadata index and are linked from Experiences. They share the standalone reader and right-hand outline, retain original images and videos, and are excluded from Study / Notes counts. Unsupported Notion embeds remain links to their original blocks.

## Courses

The Courses section is generated from `content/courses/index.json`, in index order. Each course has a short syllabus-based description, a dedicated Markdown note in `content/courses/`, and Note / Certificate buttons. Course pages reuse the standalone reader and are excluded from Study / Notes counts. Descriptions summarize course content and do not claim completion.

Add personal notes to the course's Markdown file. To activate its Certificate button, set `certificateUrl` to a public verification URL or a local PDF path such as `assets/certificates/course-name.pdf` (store the source PDF under `src/assets/certificates/`). Until then, the button remains disabled. Run `python build.py` and commit both source and generated files.
