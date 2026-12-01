"""Recalculate a copy of llm.xlsx in LibreOffice and compare it to PyTorch.

The source workbook is copied first and is never written. Each prompt is
typed into Query!A1 on that copy. LibreOffice recalculates the formulas.
Every activation block is then compared to src/reference.py.

    python src/verify.py
    python src/verify.py amox metf --keep build/verified.xlsx
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, os.path.dirname(__file__))
from reference import load, trace_prompt

ROOT = Path(__file__).resolve().parents[1]
# Symptom sentences. Each one is typed into Query!A1 and recalculated.
DEFAULT_PROMPTS = [
    'I have a headache',
    'I have a fever',
    'I have a cough',
    'headache and fever',
    'I have nausea',
    'sore throat',
]


def cell_map(run, dest):
    """Export once so the checker uses the same cell coordinates as export.py."""
    subprocess.run(
        [sys.executable, str(ROOT / 'src' / 'export.py'), '--run', str(run), '--out', str(dest)],
        check=True, capture_output=True, text=True)
    return json.loads(Path(dest).with_suffix('.cellmap.json').read_text())


def stage(src, prompt, dest):
    shutil.copy(src, dest)
    wb = load_workbook(dest)
    wb['Query']['A1'] = prompt
    formula = wb['Tokens']['C4'].value
    if not (isinstance(formula, str) and formula.startswith('=')):
        raise SystemExit(f'{dest}: Tokens!C4 lost its formula during copy ({formula!r})')
    wb.save(dest)


def recalculate(src, outdir, timeout):
    profile = outdir.parent / 'lo-profile'
    proc = subprocess.run(
        ['soffice',
         f'-env:UserInstallation={profile.resolve().as_uri()}',
         '--headless', '--norestore', '--nofirststartwizard',
         '--convert-to', 'xlsx', '--outdir', str(outdir), str(src)],
        capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        raise SystemExit(
            'LibreOffice could not recalculate the workbook.\n'
            + (proc.stderr or proc.stdout or f'exit {proc.returncode}'))
    out = outdir / src.name
    if not out.exists():
        raise SystemExit(f'LibreOffice wrote no file at {out}')
    return out


def is_nan(v):
    return isinstance(v, float) and math.isnan(v)


def compare(xlsx, tensors, cmap, tol):
    wb = load_workbook(xlsx, data_only=True)
    bad, total, worst = 0, 0, 0.0
    sample = None
    for key, rows in tensors.items():
        sheet, r, c, _n = cmap['tensors'][key]
        ws = wb[sheet]
        for p, row in enumerate(rows):
            for j, expect in enumerate(row):
                total += 1
                got = ws.cell(r + p, c + j).value
                masked = (got is None or got == '') and (expect is None or is_nan(expect))
                if masked:
                    continue
                if got is None or expect is None or is_nan(expect):
                    bad += 1
                    sample = sample or (key, p, j, got, expect)
                    continue
                err = abs(float(got) - float(expect))
                if err > worst:
                    worst = err
                if err > tol:
                    bad += 1
                    sample = sample or (key, p, j, got, expect)
    shown = wb['Query']['A7'].value
    return {'bad': bad, 'total': total, 'worst': worst, 'sample': sample, 'shown': shown}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('prompts', nargs='*', help='letters typed into Query!A1 (default: the readme names)')
    ap.add_argument('--xlsx', default=str(ROOT / 'llm.xlsx'))
    ap.add_argument('--run', default=str(ROOT / 'model'))
    ap.add_argument('--tol', type=float, default=1e-4)
    ap.add_argument('--timeout', type=int, default=2700,
                    help='seconds LibreOffice may spend on one prompt')
    ap.add_argument('--keep', help='copy the last recalculated workbook here')
    a = ap.parse_args()
    prompts = a.prompts or DEFAULT_PROMPTS
    src = Path(a.xlsx).resolve()
    if not src.exists():
        raise SystemExit(f'missing workbook: {src}')
    if shutil.which('soffice') is None:
        raise SystemExit('soffice is not on PATH. Install LibreOffice, then run this again.')
    if a.keep and Path(a.keep).resolve() == src:
        raise SystemExit('refusing to overwrite the source workbook')

    before = src.stat().st_mtime_ns
    model, vocab, _meta = load(a.run)
    with tempfile.TemporaryDirectory(prefix='excelllm-') as tmp:
        tmp = Path(tmp)
        cmap = cell_map(a.run, tmp / 'map.xlsx')
        failed = False
        for prompt in prompts:
            work = tmp / 'p'
            if work.exists():
                shutil.rmtree(work)
            (work / 'out').mkdir(parents=True)
            stage(src, prompt, work / 'in.xlsx')
            calculated = recalculate(work / 'in.xlsx', work / 'out', a.timeout)
            traced = trace_prompt(model, vocab, prompt)
            result = compare(calculated, traced['tensors'], cmap, a.tol)
            shown = result['shown']
            # LibreOffice stores a blank name as an empty cell, which openpyxl reads as None.
            shown_text = shown if isinstance(shown, str) else ''
            name_ok = shown_text.casefold() == traced['text'].casefold()
            ok = result['bad'] == 0 and name_ok
            failed = failed or not ok
            status = 'ok' if ok else 'FAIL'
            print(f'{prompt!r:12} -> {shown!s:16}  {result["total"]} cells  '
                  f'max abs {result["worst"]:.2e}  {status}', flush=True)
            if not ok and result['sample']:
                key, p, j, got, expect = result['sample']
                print(f'    first mismatch {key} position {p} column {j}: sheet {got!r}  torch {expect!r}')
            if not name_ok:
                print(f'    name: sheet {shown!r}  torch {traced["text"]!r}')
            if a.keep:
                kept = Path(a.keep)
                kept.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(calculated, kept)
        if a.keep:
            print(f'kept {a.keep}  (prompt {prompts[-1]!r})')
    if src.stat().st_mtime_ns != before:
        raise SystemExit(f'source workbook was modified: {src}')
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
