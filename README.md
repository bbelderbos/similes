# similes

Turn a concept into an original teaching simile and render it as a 4:5 social carousel (1080×1350 PNG per slide plus a PDF for LinkedIn).

```bash
uv sync && uv run playwright install chromium
uv run similes list
uv run similes render rust-ownership --theme noir --cta "Join the Rust cohort"
```

Create new similes with the `/simile` Claude Code skill (`.claude/skills/simile/`).

## Commands

`similes list [--library PATH]` shows slug, genre and concept for every simile.

`similes render SLUG [options]` writes `<out>/<slug>/<slug>-<look>-NN.png` and `<slug>-<look>.pdf`.

| Option | Default | |
|---|---|---|
| `--theme` | the genre's look | any of the 16 looks below |
| `--cta` | none | Text for an extra final slide |
| `--library` | `library` | Folder with `<slug>.toml` files |
| `--out` | `out` | Output root |

Render exits with an error if any slide's text overflows; shorten the copy.

## Simile files

`library/<slug>.toml`, validated on load. See `library/dependency-injection.toml` for a full example.

| Field | Notes |
|---|---|
| `concept`, `audience`, `aha`, `source_world` | Required |
| `simile` | Required, max 20 words |
| `hook` | Required, max 15 words |
| `breaks_down` | Required, max 25 words |
| `takeaway` | Required, max 12 words |
| `genre` | `plain`, `noir`, `fable`, `heist`, `expedition`. Each defaults to the look with the same name |
| `[[mapping]]` | 3 to 5 rows: `source`, `target` (max 4 words each), `detail` (max 12), optional `code` |
| `lang` | `en` (default) or `es` for slide labels |
| `code_lang` | Pygments lexer for `code`, default `python` |
| `image` | Optional photo path relative to `library/`, shown on the hook and simile slides |
| `tags` | Optional |

## Looks

Hook, mapping and takeaway slides of `dependency-injection` in each look. Regenerate with `uv run python scripts/gallery.py [slug]`.

**plain**

![plain](docs/looks/plain.png)

**noir**

![noir](docs/looks/noir.png)

**paper**

![paper](docs/looks/paper.png)

**blueprint**

![blueprint](docs/looks/blueprint.png)

**terminal**

![terminal](docs/looks/terminal.png)

**fable**

![fable](docs/looks/fable.png)

**heist**

![heist](docs/looks/heist.png)

**expedition**

![expedition](docs/looks/expedition.png)

**chalkboard**

![chalkboard](docs/looks/chalkboard.png)

**newsprint**

![newsprint](docs/looks/newsprint.png)

**swiss**

![swiss](docs/looks/swiss.png)

**riso**

![riso](docs/looks/riso.png)

**bauhaus**

![bauhaus](docs/looks/bauhaus.png)

**neon**

![neon](docs/looks/neon.png)

**brutalist**

![brutalist](docs/looks/brutalist.png)

**botanical**

![botanical](docs/looks/botanical.png)

Fonts are bundled in `src/similes/fonts/` (SIL Open Font License, see `LICENSES.txt`) and inlined at render time, so rendering works offline. Refetch with `uv run python scripts/fetch_fonts.py`.

The generation rubric, voice rules and cliché list live in `prompts/rubric.md`; genre voices in `genres/`.
