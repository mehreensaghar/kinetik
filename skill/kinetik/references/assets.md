# Finding, logging and cutting out assets

## Order of preference

1. **The user's files**, and anything they marked must-use. Use those exactly; do not swap a must-use picture for a "better" one.
2. **Free-licence sources**: Openverse (openverse.org), Wikimedia Commons, Unsplash, Pexels, Pixabay, NASA, the Smithsonian, the Met and other museum open-access collections, public-domain archives (Library of Congress, old engravings). Prefer CC0 / public domain; CC BY is fine with a credit; avoid NC (non-commercial) for client or monetised work.
3. **Drawn in code** (`shape`, `draw`, `ring`, `bars`, counters). Often better than a weak picture.

Never use: brand logos the user did not supply, photos of real people they did not supply, film stills, celebrity images, other creators' graphics, random results from a general image search (their licence is unknown).

## Searching

Use WebSearch / the browser to find candidates. Search the source sites directly ("site:commons.wikimedia.org espresso cup"). Prefer large pictures (1500 px+) of one subject on a plain background; they cut out cleanly. For each pick note: file, origin, page URL, licence, whether credit is needed.

Downloading: try `curl -L -o assets/found/<name>.jpg <direct file URL>`. Many sites are not reachable from the workspace; if the download is refused, don't try other ways around it. Ask the user to save the picture into `assets/user/` (or attach it), giving them the page links.

## sources.csv

`file,origin,url,licence,credit_needed`, one line per downloaded or supplied file. Cutouts inherit the line of the picture they were made from (`cutout.py` records that in `assets/made_from.json`). The build warns about any used file with no line or an unknown licence. Put the needed credits in your final message so the user can paste them into the caption.

## cutout.py recipes

| look | command flags |
|---|---|
| clean cutout with soft shadow | (none) |
| sticker with white rim | `--edge sticker` |
| torn paper collage | `--edge torn --treat halftone` (or `bw`) |
| scissor cut, flat print colours | `--edge scissor --treat duotone --colors '#4A16A6' '#F9D66B'` |
| pop-art poster | `--edge torn --treat poster --colors '#D2352B' '#F3EEE1'` |
| whole photo as a torn print | `--keep-bg --edge torn` |
| one object out of a busy picture | `--box 0.42,0.18,0.62,1` (fractions) |
| a person | `--model u2net_human_seg` |

Read its warnings: "runs off the picture edge" means a straight cut will show, so place that side off-frame or behind something; "soft, uncertain edge" means look closely; "small picture" gives the largest size it can be shown without blur. Transparent PNGs and GIFs from the user keep their own edge.

Alternatives when a cutout fails: try the other model, a tighter `--box`, a different picture, or the Canva connector's background remover if the user has Canva connected.

## GIFs and clips

`python SKILL/scripts/ingest.py <proj> --clip name file.gif` (also .mp4/.webm/.mov). Then a `clip` layer with `"name": "name"`. Must-use clips go in `must_use` as `assets/clips/name`.
