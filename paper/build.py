"""Build from author files and two verified APT dependencies in a temporary tree."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
URL = 'https://drive.google.com/uc?export=download&id=1RVzji6AdDbUVwm3pEi8ZamCeye9p6N91'
ZIP_SHA = '3aec346dd67f099cbbbb92c6b37afb3c1e1c23faa0f5a9d456c6c25cbfa4c40a'
PREFIX = 'Templates and Style Files (2026 07 29)/'


def collect(source, archive):
    if archive:
        data = archive.read_bytes()
    else:
        with urlopen(URL, timeout=60) as response:
            data = response.read(1024*1024)
    if sha256(data).hexdigest() != ZIP_SHA:
        raise SystemExit('Unexpected APT archive. See paper/README.md for --apt-zip.')
    hashes = {line.split()[1]: line.split()[0]
              for line in (HERE/'APT.sha256').read_text().splitlines()}
    with ZipFile(BytesIO(data)) as z:
        for name in ('apt.cls', 'APT.bst'):
            content = z.read(PREFIX + name)
            if sha256(content).hexdigest() != hashes['manuscript/'+name]:
                raise SystemExit('Unexpected APT dependency ' + name)
            with (source/name).open('xb') as f:
                f.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apt-zip', type=Path, help='Use a local copy of the original APT archive')
    parser.add_argument('--output', type=Path, help='Save the rebuilt PDF to a new path')
    args = parser.parse_args()
    published, = HERE.glob('*.pdf')
    with tempfile.TemporaryDirectory(prefix='rounding-') as work:
        src = Path(work)/'manuscript'
        shutil.copytree(HERE/'manuscript', src)
        collect(src, args.apt_zip)
        print('Verified the APT archive and both style files.')
        run = subprocess.run(['latexmk', '-norc', '-pdf', '-no-shell-escape',
                              '-interaction=nonstopmode', '-halt-on-error', 'main.tex'],
                             cwd=src, capture_output=True)
        if run.returncode:
            raise SystemExit((run.stdout+run.stderr).decode(errors='replace')[-3000:])
        log = (src/'main.log').read_text(errors='replace')
        biblog = (src/'main.blg').read_text(errors='replace')
        if re.search(r'Warning|Overfull|Underfull|Missing character|LaTeX Error', log+biblog):
            raise SystemExit('Inspect the build. A TeX or BibTeX diagnostic was produced.')
        if (src/'main.bbl').read_text().count(r'\bibitem') != 19:
            raise SystemExit('Expected 19 references.')
        pdf = src/'main.pdf'
        def pages(p):
            return subprocess.check_output(['pdftotext','-layout',p,'-']).split(b'\f')
        reference, rebuilt = pages(published), pages(pdf)
        if reference != rebuilt or len(rebuilt) != 26:
            raise SystemExit('The extracted pages differ. Check TeX, fonts and Poppler versions.')
        for page in range(1,26):
            def ppm(p):
                return subprocess.check_output(['pdftoppm','-r','96','-f',str(page),
                                                '-l',str(page),'-singlefile',p])
            if ppm(pdf) != ppm(published):
                raise SystemExit(f'Page {page} differs at 96 dpi. Check fonts and renderer.')
        print('Matched 19 references, extracted text and 25 rendered pages at 96 dpi.')
        print('Rebuilt SHA-256', sha256(pdf.read_bytes()).hexdigest())
        print('PDF byte match:', pdf.read_bytes() == published.read_bytes())
        if args.output:
            with args.output.open('xb') as f:
                f.write(pdf.read_bytes())


if __name__ == '__main__':
    main()
