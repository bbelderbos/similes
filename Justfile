# List recipes
default:
    @just --list

# Install dependencies and the Chromium renderer
setup:
    uv sync
    uv run playwright install chromium

# Format, lint, typecheck, test
check:
    uv run ruff format .
    uv run ruff check --fix .
    uv run ty check .
    uv run pytest -q

test:
    uv run pytest -q

# List similes in the library
list:
    uv run similes list

# Render a simile, e.g. `just render rust-ownership-book chalkboard "Join the cohort"`
render slug theme="" cta="":
    uv run similes render {{slug}} {{ if theme != "" { "--theme " + theme } else { "" } }} --cta "{{cta}}"

# Render a simile in all 16 looks
render-all slug:
    for look in $(uv run python -c "from similes.models import Look; print(*Look)"); do uv run similes render {{slug}} --theme $look; done

# Rebuild the README gallery from a simile
gallery slug="dependency-injection":
    uv run python scripts/gallery.py {{slug}}

# Refetch the bundled Google Fonts
fonts:
    uv run python scripts/fetch_fonts.py

# Run the MCP server on stdio
mcp:
    uv run similes-mcp

# Deploy the landing page to Cloudflare Pages
deploy:
    wrangler pages deploy site --project-name similes --branch main
