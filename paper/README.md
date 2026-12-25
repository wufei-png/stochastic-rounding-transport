# Author manuscript

[PDF](Optimal-terminal-coupling-and-resolution-limits-in-stochastic-rounding-with-feedback.pdf) · [Abstract](abstract.txt) · [LaTeX](manuscript/main.tex) · [Bibliography](manuscript/references.bib)

Fei Wu · Shanghai Jiao Tong University, China · [ORCID](https://orcid.org/0009-0008-1508-7635) · [wufeii.sjtu@gmail.com](mailto:wufeii.sjtu@gmail.com)

The PDF is the author's manuscript. Page 24 describes the use of OpenAI Codex in the research, writing and example calculations. Page 25 contains the acknowledgements and links to [v1.0.1](https://github.com/wufei-png/stochastic-rounding-transport/releases/tag/v1.0.1).

## Acknowledgements

I thank members of the research group at Shanghai Jiao Tong University for helpful discussions and access to computing resources.

## Rebuild the PDF

Use Python 3.10+, TeX Live with pdfLaTeX, BibTeX and latexmk, and Poppler's `pdftotext` and `pdftoppm`. The release build used TeX Live 2026 (pdfTeX 1.40.29). Run from the directory containing `paper/`.

```sh
python3 paper/build.py --output rebuilt.pdf
```

The script retrieves the [APT templates and style files](https://www.appliedprobability.org/author-information), verifies the archive and [both dependencies](APT.sha256), and builds in a temporary directory with shell escape disabled. It checks the bibliography count, compares extracted text and compares all 25 rendered pages at 96 dpi. It also reports byte equality. Different TeX, font or Poppler versions can affect the comparison. Use a fresh output filename or omit `--output` to discard the build.

For an offline build, supply a local copy of the original [APT ZIP](https://drive.google.com/uc?export=download&id=1RVzji6AdDbUVwm3pEi8ZamCeye9p6N91).

```sh
python3 paper/build.py --apt-zip /path/to/APT.zip
```

The required archive is *Templates and Style Files (2026 07 29)*, SHA-256 `3aec346dd67f099cbbbb92c6b37afb3c1e1c23faa0f5a9d456c6c25cbfa4c40a`. A later archive at the same URL will fail verification. The numerical examples run independently of TeX and the APT download.

## Files and rights

[SHA256SUMS](SHA256SUMS) covers the author files and PDF, abstract, instructions, build script and dependency hashes. Check it inside `paper/` with `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS`.

The Applied Probability Trust supplies `apt.cls` and `APT.bst` under its own terms. This distribution omits both files. The script reads only these two entries from the verified ZIP without modifying their contents. Cited articles remain with their respective rights holders. The text and figures here are author materials. No publisher edition is included.
