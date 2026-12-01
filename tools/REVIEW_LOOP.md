# The review loop

Every change to this book, large or small, goes through the same six steps. A change is reported as done only when the audit and the visual check are both clean.

```mermaid
flowchart LR
    A[1. Compare<br>PDF page beside the screen] --> B[2. Change<br>spec, text or picture]
    B --> C[3. Rebuild<br>pages regenerated from data]
    C --> D[4. Audio<br>only new or changed text]
    D --> E[5. Audit<br>desktop and phone width]
    E --> F[6. Look<br>screenshot of the result]
    F -- problem found --> A
    F -- clean --> G([Reported as done])
```

## The steps

| Step | What happens | Tool |
| --- | --- | --- |
| 1. Compare | Look at the PDF page and the current ADT screen side by side | PDF page renders, screenshots |
| 2. Change | Edit the data that describes the screen: its spec, a text string, or a picture | `tools/specs/*.json`, `content/i18n/sq-XK/texts.json`, `tools/imgtool.py` |
| 3. Rebuild | Regenerate the pages, reading order, table of contents, manifest and offline copy | `tools/build_lessons.py` |
| 4. Audio | Generate recordings only for text that is new or changed | `tools/make_tts.py` |
| 5. Audit | Open the changed screens in a browser at desktop and phone width and report problems | `tools/audit.mjs` |
| 6. Look | View a screenshot of the result; if anything is wrong, go round again | Audit screenshots |

## Commands

Run from the repository root.

```bash
# 3. Rebuild
python3 tools/build_lessons.py

# 4. Audio: everything that is missing or out of date, or named text IDs only
python3 tools/make_tts.py
python3 tools/make_tts.py --ids pg009_im001 pg065_im001

# Rebuild once more so the offline copy picks up the new audio list
python3 tools/build_lessons.py

# 5. Audit: serve the book, then audit the changed screens (or leave out ONLY for all 257)
python3 -m http.server 8765 &
ONLY='pg065_sec001|pg010_sec00[13]' node tools/audit.mjs /path/to/output http://127.0.0.1:8765/
```

The audit writes `report.json` and one desktop screenshot per screen into the output folder. Step 6 is opening those screenshots.

Two details that cost time when missed:

- The address given to the audit must end with a slash, otherwise every screen reports "did not load".
- The audit needs the plain web server above. It does not work through the picture review server on port 8770.

## Why it works as a loop

- **Pages are generated, never hand-edited.** A screen is described once as data, and one template draws every screen. A fix to the template fixes all 254 lesson screens at once, and layout cannot drift between pages. Hand edits to `pgNNN_sec*.html` are overwritten by the next build.
- **Audio follows text automatically.** The audio step compares each text with what was last recorded (`tools/tts_manifest.json`), so nothing is re-recorded unnecessarily and nothing changed is missed.
- **The audit is scoped.** It can run on the whole book or only on the screens just changed, which keeps each cycle to a few minutes.

## What the audit checks on each screen

- script errors and files that fail to load;
- content overflowing the screen at 1280 px and 390 px width;
- broken pictures and pictures without a description;
- buttons, fields and links without an accessible name;
- touch targets smaller than 44 px;
- activities without a Submit button.

## What the loop does not check

- Whether a picture description is accurate: read it against the picture in step 6.
- Whether the Albanian text or audio is correct: this needs an Albanian speaker.
- How the screen works with a screen reader or other assistive technology.
- Screens that were not changed: run the audit without `ONLY` for a full pass.

## Things to remember in step 2

- A picture description defined in a spec file's `"texts"` block overrides `texts.json` at build time. Change it in the spec.
- When a picture changes, update its description in the same step, so step 4 records the new wording.
- A picture that is on no screen has no recording. Putting it on a screen makes step 4 generate one.
