# Static Site Generator

A Python-based static site generator from the Boot.dev curriculum. It takes Markdown files living under `content/`, feeds them through a minimal template, and publishes everything (plus your static assets) into `docs/`, ready to upload as-is or host with GitHub Pages.

## Highlights

- Converts Markdown into semantic HTML with support for headings, paragraphs, block quotes, fenced code blocks, ordered/unordered lists, inline emphasis, links, and images.
- Copies everything from `static/` into `docs/` so images, stylesheets, and other assets stay in sync with the rendered pages.
- Plug-in template (`template.html`) with `{{ Title }}` and `{{ Content }}` placeholders for swapping in your own layout.
- Optional base path argument to make relative links work when deploying under a subfolder (e.g., GitHub Pages).
- Pure standard-library Python—no third-party dependencies required.

## Repository Layout

```text
build.sh        # Example build for GitHub Pages (base path "/static_site_generator/")
content/        # Author your Markdown here; folder structure becomes URL structure
docs/           # Generated site output (committed for GitHub Pages preview)
main.sh         # Legacy helper script (update the serve path to match your output dir)
src/            # Generator source code and unit tests
static/         # CSS, images, and other assets copied verbatim into docs/
template.html   # HTML shell used for every generated page
test.sh         # Convenience test runner
```

## Getting Started

1. Install Python 3.10+.
2. Clone the repository and move into it: `git clone <repo> && cd static_site_generator`.
3. (Optional) Create a virtual environment if you plan to extend the project.
4. No packages to install—everything runs on the standard library.

## Generate the Site

```bash
# Basic build (outputs to docs/ with root-relative links)
python3 src/main.py

# Build for a subdirectory deployment, e.g., GitHub Pages at https://<user>.github.io/static_site_generator/
python3 src/main.py "/static_site_generator/"
```

The command will:

- Wipe and repopulate `docs/` with the contents of `static/`.
- Recursively walk `content/`, convert every `*.md` file to HTML, and mirror the folder structure in `docs/`.
- Inject the generated HTML into `template.html`, setting `{{ Title }}` from the first-level heading in each Markdown file.
- Rewrite leading `/` in `href` and `src` attributes so links keep working when served from the provided base path.

### Preview Locally

```bash
python3 src/main.py
cd docs
python3 -m http.server 8888
```

Visit `http://localhost:8888` to browse the generated site.

> `main.sh` mirrors these steps but still points to a legacy `public/` directory. Update it to `docs/` if you prefer using the script.

### GitHub Pages Workflow

- Keep `docs/` committed on the default branch.
- Run `./build.sh` (or `python3 src/main.py "/your-base-path/"`) before pushing so link rewriting matches your GitHub Pages URL.
- In repository settings, set Pages to serve from the `docs/` folder on the `main` branch.

## Authoring Content

- Place Markdown files anywhere under `content/`. The folder structure becomes the URL path (e.g., `content/blog/post/index.md` → `/blog/post/index.html`).
- Every Markdown file must start with a `# H1` line; the generator uses it for the HTML `<title>` element. Missing the heading raises a `ValueError`.
- Supported Markdown features:
  - Headings `#` ... `######`
  - Paragraphs and line breaks
  - Block quotes starting with `>`
  - Fenced code blocks wrapped in triple backticks
  - Ordered and unordered lists (single level)
  - Inline emphasis: `**bold**`, `_italic_`, `` `code` ``
  - Links `[label](url)` and images `![alt](url)`
- Anything the parser does not recognise is emitted as plain text, so you can still mix in raw HTML when needed.

## Customising the Look

- `template.html` wraps every page. Replace or extend it, keeping the `{{ Title }}` and `{{ Content }}` placeholders intact.
- Static assets live under `static/`. Add CSS, JavaScript, fonts, or images there—they will be copied into the same structure under `docs/` on each build.
- Update the `<link href="/index.css">` line in `template.html` if you rename or relocate the main stylesheet.

## Testing

```bash
PYTHONPATH=./src python3 -m unittest discover -s src/tests
```

This runs 60 unit tests that cover Markdown parsing, HTML node rendering, and utility helpers. The existing suite documents corner cases (for example, how fenced code blocks and block quotes are parsed) and is a good starting point before refactoring the parser.

## Limitations & Ideas

- Nested lists are not yet supported (`extractors.get_list_children` contains a TODO for recursive handling).
- There is no front matter support for metadata beyond the first heading.
- The output directory and template path are hard-coded in `src/main.py`; consider promoting them to command-line arguments if you need more flexibility.
- Base path rewriting uses a naive string replace for `href="/` and `src="/`; relative paths or more complex HTML might require a smarter HTML-aware transformation.

## TODO

- Add an automated GitHub Pages deploy pipeline (e.g., GitHub Actions that runs the build with the correct base path and publishes `docs/`).
- Teach the Markdown parser to handle nested lists recursively and render them as proper nested `<ul>` / `<ol>` structures.
- Promote configurable inputs (template path, content directory, output directory, base path) to CLI flags to make scripting and future integrations easier.
- Introduce optional metadata/front matter parsing so templates can access page-level data beyond the first heading.
