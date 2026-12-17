"""Run from a fresh clone with 'python scripts/build.py'."""
from pathlib import Path
import subprocess
from prepare import main, ROOT
from verify import verify

if __name__=='__main__':
    main()  # Quarto resolves includes while reading the project, before pre-render hooks.
    subprocess.run(['quarto','render'],cwd=ROOT,check=True)
    # Quarto's HTML postprocessor can strip the doctype when using a custom template.
    for page in (ROOT/'_site').glob('*.html'):
        body=page.read_text(encoding='utf8')
        if not body.lstrip().lower().startswith('<!doctype html>'):
            page.write_text('<!doctype html>\n'+body,encoding='utf8')
    verify()
