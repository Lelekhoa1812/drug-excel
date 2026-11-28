"""Download public drug-name fields and write data/drugs.txt.

Sources are bulk files that publish generic names, brand names, or ingredient
names. Narrative label text is not stored. Raw archives stay in data/raw and
are not part of the training file.

The training file is a list of a–z names. It does not recommend a treatment.
"""
import argparse
import csv
import io
import json
import os
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from names import MAX_LEN, MIN_LEN, extract_names

ROOT = Path(__file__).resolve().parents[1]

# RXNCONSO.RRF column order from the NLM RxNorm technical documentation.
# Confirmed at runtime: SAB is field 11 and the name is field 14.
RXN_SAB = 11
RXN_TTY = 12
RXN_STR = 14
RXN_SUPPRESS = 16
RXN_TTYS = frozenset({'IN', 'PIN', 'BN'})


def curl(url, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f'cached {dest.name}', flush=True)
        return
    tmp = dest.with_suffix(dest.suffix + '.part')
    print(f'get {url}', flush=True)
    subprocess.run(
        ['curl', '-fL', '--retry', '4', '--retry-delay', '2', '-sS', '-o', str(tmp), url],
        check=True)
    tmp.replace(dest)


def zip_json(path: Path):
    with zipfile.ZipFile(path) as zf:
        names = [n for n in zf.namelist() if n.endswith('.json')]
        if len(names) != 1:
            raise SystemExit(f'{path} has {len(names)} json members')
        with zf.open(names[0]) as fh:
            return json.load(fh)


def add_text(bucket, source, text, sink):
    names = extract_names(text)
    if not names:
        return 0
    bucket[source].update(names)
    sink.update(names)
    return 1


def add_many(bucket, source, texts, sink):
    hit = 0
    for text in texts:
        if isinstance(text, str):
            hit += add_text(bucket, source, text, sink)
        elif isinstance(text, list):
            for item in text:
                if isinstance(item, str):
                    hit += add_text(bucket, source, item, sink)
    return hit


def openfda_product(bucket, source, rows, core, brand):
    """Name fields only. Indication and label prose are ignored."""
    n = 0
    for row in rows:
        n += 1
        add_many(bucket, source, [row.get('generic_name')], core)
        add_many(bucket, source, [row.get('brand_name'), row.get('brand_name_base')], brand)
        for ing in row.get('active_ingredients') or []:
            if isinstance(ing, dict):
                add_text(bucket, source, ing.get('name'), core)
        of = row.get('openfda') or {}
        add_many(bucket, source, [of.get('generic_name'), of.get('substance_name')], core)
        add_many(bucket, source, [of.get('brand_name')], brand)
        for prod in row.get('products') or []:
            if not isinstance(prod, dict):
                continue
            add_text(bucket, source, prod.get('brand_name'), brand)
            for ing in prod.get('active_ingredients') or []:
                if isinstance(ing, dict):
                    add_text(bucket, source, ing.get('name'), core)
    return n


def load_ndc_product(path: Path, bucket, core, brand):
    source = 'fda_ndc_product'
    with zipfile.ZipFile(path) as zf:
        member = next(n for n in zf.namelist() if n.endswith('product.txt'))
        with zf.open(member) as fh:
            text = io.TextIOWrapper(fh, encoding='latin-1', newline='')
            reader = csv.DictReader(text, delimiter='\t')
            fields = reader.fieldnames or []
            generic = [f for f in fields if f.upper() in {'NONPROPRIETARYNAME', 'SUBSTANCENAME'}]
            trade = [f for f in fields if f.upper() == 'PROPRIETARYNAME']
            if not generic or not trade:
                raise SystemExit(f'NDC product header missing name columns: {fields[:12]}')
            n = 0
            for row in reader:
                n += 1
                for f in generic:
                    add_text(bucket, source, row.get(f), core)
                for f in trade:
                    add_text(bucket, source, row.get(f), brand)
    return n


def load_orange_book(path: Path, bucket, core, brand):
    source = 'fda_orange_book'
    with zipfile.ZipFile(path) as zf:
        member = next(n for n in zf.namelist() if n.lower().endswith('products.txt'))
        raw = zf.read(member).decode('latin-1')
    lines = raw.splitlines()
    header_i = next(i for i, line in enumerate(lines) if 'Ingredient' in line and '~' in line)
    reader = csv.DictReader(lines[header_i:], delimiter='~')
    fields = reader.fieldnames or []
    ingredient = next((f for f in fields if f and 'ingredient' in f.lower()), None)
    trade = next((f for f in fields if f and 'trade' in f.lower()), None)
    if not ingredient or not trade:
        raise SystemExit(f'Orange Book header missing name columns: {fields}')
    n = 0
    for row in reader:
        n += 1
        add_text(bucket, source, row.get(ingredient), core)
        add_text(bucket, source, row.get(trade), brand)
    return n


def load_nsde(path: Path, bucket, seen):
    source = 'fda_nsde'
    with zipfile.ZipFile(path) as zf:
        csvs = [n for n in zf.namelist() if n.lower().endswith('.csv')]
        texts = [n for n in zf.namelist() if n.lower().endswith('.txt')]
        member = (csvs or texts)[0]
        text = io.TextIOWrapper(zf.open(member), encoding='utf-8-sig', newline='')
        reader = csv.DictReader(text)
        fields = [f for f in (reader.fieldnames or []) if f and 'name' in f.lower()]
        if not fields:
            raise SystemExit(f'NSDE header has no name column: {reader.fieldnames}')
        n = 0
        for row in reader:
            n += 1
            for f in fields:
                add_text(bucket, source, row.get(f), seen)
    return n


def load_rxnorm(path: Path, bucket, core):
    source = 'rxnorm_prescribe'
    with zipfile.ZipFile(path) as zf:
        member = next(n for n in zf.namelist() if n.endswith('RXNCONSO.RRF'))
        n = 0
        kept = 0
        with zf.open(member) as fh:
            for line in io.TextIOWrapper(fh, encoding='utf-8', errors='replace'):
                parts = line.rstrip('\n').split('|')
                if len(parts) <= RXN_SUPPRESS:
                    continue
                n += 1
                if n == 1:
                    sab, tty, name = parts[RXN_SAB], parts[RXN_TTY], parts[RXN_STR]
                    if not sab.isupper() or not tty.isupper() or not any(c.isalpha() for c in name):
                        raise SystemExit(
                            f'RXNCONSO columns do not match the NLM layout: {parts[:15]}')
                if parts[RXN_SAB] != 'RXNORM':
                    continue
                if parts[RXN_TTY] not in RXN_TTYS:
                    continue
                if parts[RXN_SUPPRESS] not in ('N', ''):
                    continue
                kept += add_text(bucket, source, parts[RXN_STR], core)
    return n, kept


def load_ema(path: Path, bucket, core, brand):
    source = 'ema_medicines'
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = ws.iter_rows(values_only=True)
    header = None
    header_row = None
    for i, row in enumerate(rows):
        cells = [str(c).strip() if c is not None else '' for c in row]
        joined = ' | '.join(cells).lower()
        if 'name of medicine' in joined or 'non-proprietary' in joined:
            header = cells
            header_row = i
            break
        if i > 40:
            break
    if not header:
        raise SystemExit('EMA sheet has no medicine-name header')
    core_i = [i for i, h in enumerate(header) if any(
        s in h.lower() for s in ('non-proprietary', 'active substance'))]
    brand_i = [i for i, h in enumerate(header) if 'name of medicine' in h.lower()]
    if not core_i or not brand_i:
        raise SystemExit(f'EMA header has no name columns: {header}')
    n = 0
    for row in rows:
        n += 1
        for i in core_i:
            if i < len(row):
                add_text(bucket, source, '' if row[i] is None else str(row[i]), core)
        for i in brand_i:
            if i < len(row):
                add_text(bucket, source, '' if row[i] is None else str(row[i]), brand)
    wb.close()
    return n, header_row


def label_partitions(manifest):
    drug = manifest['results']['drug']
    parts = drug['label']['partitions']
    return [p['file'] for p in parts], drug['label'].get('total_records')


def training_names(core, brand):
    """Ingredient, RxNorm, and approved-product names.

    NSDE and raw NDC brand strings are counted in the manifest, then left out
    of the training file. Those fields contain product codes and kit names.
    """
    kept = set(core) | set(brand)
    kept.discard('saurus')
    return sorted(kept)


def write_outputs(root: Path, bucket, records, notes, names):
    data = root / 'data'
    data.mkdir(parents=True, exist_ok=True)
    (data / 'drugs.txt').write_text(''.join(n + '\n' for n in names))
    dino = data / 'dinos.txt'
    if dino.exists():
        dino.unlink()
    source_rows = []
    for sid, counts in bucket.items():
        source_rows.append({
            'id': sid,
            'records': records[sid],
            'names': len(counts),
            'url': notes[sid]['url'],
            'licence': notes[sid]['licence'],
        })
    manifest = {
        'built': '2026-11-28',
        'min_len': MIN_LEN,
        'max_len': MAX_LEN,
        'unique_names': len(names),
        'source_records': sum(records.values()),
        'sources': source_rows,
        'task': 'drug-name suggestion from public nomenclature. Not a treatment recommendation.',
    }
    (data / 'manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    lines = [
        '# Training data',
        '',
        '`drugs.txt` is a list of public drug names, one a–z name per line.',
        'Each name is 4–20 letters. Salt words and dosage forms are removed.',
        'Training names come from ingredient fields, RxNorm IN/PIN/BN, and approved brand names.',
        'A name that appears only as a listing brand or an NSDE product code is left out.',
        'The file is a name list. It is not a treatment recommendation.',
        '',
        f'Source records read: {manifest["source_records"]:,}.',
        f'Unique names kept: {manifest["unique_names"]:,}.',
        '',
        'Raw archives are downloaded to `data/raw/` and are not committed.',
        'Narrative label text is not stored.',
        '',
    ]
    for row in source_rows:
        lines.append(f'- `{row["id"]}`: {row["records"]:,} records, {row["names"]:,} names. '
                     f'{row["licence"]}. {row["url"]}')
    lines += [
        '',
        'openFDA data is CC0 1.0. Requested credit: Data provided by the U.S. Food and Drug Administration (https://open.fda.gov).',
        'FDA website files are U.S. government works.',
        'RxNorm prescribable strings with SAB=RXNORM are NLM normalised names. Courtesy of the U.S. National Library of Medicine.',
        'Only term types IN, PIN, and BN are kept. The RxNorm RRF file is not committed.',
        'EMA medicine names are included with this acknowledgement: Source: European Medicines Agency.',
        'Brand names remain trademarks of their owners.',
        '',
    ]
    (data / 'SOURCES.md').write_text('\n'.join(lines))
    return manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', default=str(ROOT))
    a = ap.parse_args()
    root = Path(a.root)
    raw = root / 'data' / 'raw'
    raw.mkdir(parents=True, exist_ok=True)

    curl('https://api.fda.gov/download.json', raw / 'download.json')
    manifest = json.loads((raw / 'download.json').read_text())
    drug = manifest['results']['drug']
    ndc_url = drug['ndc']['partitions'][0]['file']
    orange_url = drug['orangebook']['partitions'][0]['file']
    drugsfda_url = drug['drugsfda']['partitions'][0]['file']
    label_urls, label_total = label_partitions(manifest)

    files = {
        'openfda_ndc': (ndc_url, raw / 'drug-ndc.json.zip'),
        'openfda_orangebook': (orange_url, raw / 'drug-orangebook.json.zip'),
        'openfda_drugsfda': (drugsfda_url, raw / 'drug-drugsfda.json.zip'),
        'fda_ndc_product': ('https://www.accessdata.fda.gov/cder/ndctext.zip', raw / 'ndctext.zip'),
        'fda_orange_book': ('https://www.fda.gov/media/76860/download', raw / 'orangebook.zip'),
        'fda_nsde': ('https://download.open.fda.gov/Comprehensive_NDC_SPL_Data_Elements_File.zip',
                     raw / 'nsde.zip'),
        'rxnorm_prescribe': ('https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip',
                             raw / 'rxnorm-prescribe.zip'),
        'ema_medicines': ('https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx',
                          raw / 'ema-medicines.xlsx'),
    }
    for url, dest in files.values():
        curl(url, dest)
    for i, url in enumerate(label_urls, start=1):
        curl(url, raw / f'drug-label-{i:04d}.json.zip')

    notes = {
        'openfda_ndc': {'url': ndc_url, 'licence': 'CC0 1.0'},
        'openfda_orangebook': {'url': orange_url, 'licence': 'CC0 1.0'},
        'openfda_drugsfda': {'url': drugsfda_url, 'licence': 'CC0 1.0'},
        'openfda_label_names': {
            'url': 'https://open.fda.gov/apis/drug/label/',
            'licence': 'CC0 1.0 name fields only; label prose not stored',
        },
        'fda_ndc_product': {
            'url': 'https://www.accessdata.fda.gov/cder/ndctext.zip',
            'licence': 'U.S. government work',
        },
        'fda_orange_book': {
            'url': 'https://www.fda.gov/media/76860/download',
            'licence': 'U.S. government work',
        },
        'fda_nsde': {
            'url': 'https://download.open.fda.gov/Comprehensive_NDC_SPL_Data_Elements_File.zip',
            'licence': 'U.S. government work',
        },
        'rxnorm_prescribe': {
            'url': 'https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip',
            'licence': 'NLM RxNorm prescribable content, SAB=RXNORM, TTY in IN PIN BN',
        },
        'ema_medicines': {
            'url': 'https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx',
            'licence': 'EMA, redistribution with acknowledgement',
        },
    }
    bucket = {sid: Counter() for sid in notes}
    records = {}
    core, brand, listed = set(), set(), set()

    print('parse openfda ndc', flush=True)
    records['openfda_ndc'] = openfda_product(
        bucket, 'openfda_ndc', zip_json(files['openfda_ndc'][1])['results'], core, listed)
    print('parse openfda orange book', flush=True)
    records['openfda_orangebook'] = openfda_product(
        bucket, 'openfda_orangebook', zip_json(files['openfda_orangebook'][1])['results'], core, brand)
    print('parse openfda drugs@fda', flush=True)
    records['openfda_drugsfda'] = openfda_product(
        bucket, 'openfda_drugsfda', zip_json(files['openfda_drugsfda'][1])['results'], core, brand)

    records['openfda_label_names'] = 0
    for i in range(1, len(label_urls) + 1):
        path = raw / f'drug-label-{i:04d}.json.zip'
        print(f'parse label {i}/{len(label_urls)}', flush=True)
        rows = zip_json(path)['results']
        records['openfda_label_names'] += len(rows)
        for row in rows:
            of = row.get('openfda') or {}
            add_many(bucket, 'openfda_label_names', [of.get('generic_name'), of.get('substance_name')], core)
            add_many(bucket, 'openfda_label_names', [of.get('brand_name')], listed)
        del rows
        path.unlink()
    if label_total is not None and records['openfda_label_names'] != label_total:
        print(f'label record count {records["openfda_label_names"]} != manifest {label_total}', flush=True)

    print('parse fda ndc product', flush=True)
    records['fda_ndc_product'] = load_ndc_product(files['fda_ndc_product'][1], bucket, core, listed)
    print('parse orange book', flush=True)
    records['fda_orange_book'] = load_orange_book(files['fda_orange_book'][1], bucket, core, brand)
    print('parse nsde', flush=True)
    records['fda_nsde'] = load_nsde(files['fda_nsde'][1], bucket, listed)
    print('parse rxnorm', flush=True)
    rx_rows, rx_kept = load_rxnorm(files['rxnorm_prescribe'][1], bucket, core)
    records['rxnorm_prescribe'] = rx_rows
    print(f'rxnorm rows {rx_rows} name rows {rx_kept}', flush=True)
    print('parse ema', flush=True)
    ema_rows, ema_header = load_ema(files['ema_medicines'][1], bucket, core, brand)
    records['ema_medicines'] = ema_rows
    print(f'ema data rows {ema_rows} header at {ema_header}', flush=True)
    print(f'lanes core {len(core)} brand {len(brand)} listed-only {len(listed)}', flush=True)

    out = write_outputs(root, bucket, records, notes, training_names(core, brand))
    print(json.dumps({k: out[k] for k in ('unique_names', 'source_records')}, indent=1))
    if out['source_records'] < 100_000:
        raise SystemExit(f'source records {out["source_records"]} are below 100000')
    if out['unique_names'] < 3000:
        raise SystemExit(f'unique names {out["unique_names"]} are below 3000')


if __name__ == '__main__':
    main()
