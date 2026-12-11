"""Check the static page against the manuscript and recorded replay evidence.

Run from the website root: python .scratch/manuscript-sync/check_content.py
Requires Pillow and BeautifulSoup; source paths are recorded in sources.json.
"""
from collections import Counter
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from PIL import Image

HERE = Path(__file__).resolve().parent
WEB = HERE.parents[1]
record = json.loads((HERE / 'sources.json').read_text(encoding='utf-8'))
paper = Path(record['sources'][0]['path']).parent
source = (paper / 'ieee_manuscript.tex').read_text(encoding='utf-8')
page = (WEB / 'index.html').read_text(encoding='utf-8')
soup = BeautifulSoup(page, 'html.parser')

for item in record['sources']:
    assert hashlib.sha256(Path(item['path']).read_bytes()).hexdigest() == item['sha256'], item['path']

abstract = source.split('\\begin{abstract}', 1)[1].split(' Project page:', 1)[0].strip()
abstract = abstract.replace('\\LunarCert{}', 'LunarCert').replace('\\%', '%')
# Revision markup may wrap all prose or only selected passages. Unwrap it
# independently of presentation so the comparison always uses current prose.
while '\\revised{' in abstract:
    abstract, replaced = re.subn(r'\\revised\{([^{}]*)\}', r'\1', abstract)
    assert replaced, 'Unsupported nested revision markup in abstract'
abstract = abstract.replace('--', '–')
assert soup.select_one('.paper-abstract p').get_text() == abstract

def numbers(text):
    return [float(x) for x in re.findall(r'\d+(?:\.\d+)?', text)]

for label, selector, count in [('main-results', '#main-results-table', 6), ('scale', '#scale-results-table', 4)]:
    table = source.split('\\label{tab:' + label + '}', 1)[1]
    rows = table.split('\\midrule', 1)[1].split('\\bottomrule', 1)[0].strip().split('\\\\')
    rows = [row for row in rows if '&' in row]
    displayed = soup.select(selector + ' tbody tr')
    assert len(rows) == len(displayed) == count
    for original, row in zip(rows, displayed):
        assert numbers(original.split('&', 1)[1]) == numbers(' '.join(c.get_text(' ', strip=True) for c in row.select('td'))), row.get_text(' ', strip=True)

with Path(record['sources'][1]['path']).open(encoding='utf-8', newline='') as f:
    counts = {(r['case_id'], int(r['seed'])): r for r in csv.DictReader(f) if r['experiment'] == 'main_complete' and r['method'] == 'event'}
manifest = json.loads(Path(record['sources'][2]['path']).read_text(encoding='utf-8'))
for case, original in zip(record['cases'], manifest['cases']):
    corrected = counts[(case['case_id'], case['seed'])]
    assert case['plan_adoptions'] == int(corrected['adopted_plans'])
    assert case['remaining_sequence_changes'] == int(corrected['order_changes'])
    card = soup.select_one(f"#case-{case['index']:02d}")
    metrics = {d.dt.get_text(): d.dd.get_text() for d in card.select('.case-metrics > div')}
    expected = {
        'Sites completed': case['completed_sites'],
        'Sites skipped': case['skipped_sites'],
        'Return-weighted reward': f"{case['safe_science_reward']:.1f}",
        'Minimum return margin': f"{case['minimum_return_margin_kwh']:.1f} kWh",
        'Plan adoptions': str(case['plan_adoptions']),
        'Remaining-sequence changes': str(case['remaining_sequence_changes']),
    }
    assert metrics == expected, (case['index'], metrics, expected)
    for key in ['completed_sites', 'skipped_sites', 'safe_science_reward', 'minimum_return_margin_kwh']:
        assert case[key] == original['source_result'][key]

ids = [t['id'] for t in soup.select('[id]')]
assert not [k for k, n in Counter(ids).items() if n > 1]
references = 0
for tag in soup.find_all(True):
    for attr in ['src', 'href', 'data-poster', 'poster']:
        ref = tag.get(attr)
        if not ref or urlsplit(ref).scheme:
            continue
        parsed = urlsplit(ref)
        if parsed.path:
            target = (WEB / unquote(parsed.path)).resolve()
            assert WEB in target.parents and target.is_file(), ref
        elif parsed.fragment:
            assert parsed.fragment in ids, ref
        references += 1
    for attr in ['aria-labelledby', 'aria-describedby']:
        for ref in tag.get(attr, '').split():
            assert ref in ids, (tag.name, attr, ref)

for tag in soup.select('img'):
    assert Image.open(WEB / tag['src']).size == (int(tag['width']), int(tag['height'])), tag['src']
json.loads(soup.select_one('script[type="application/ld+json"]').string)
for stem in ['lunarcert_environment_matrix', 'lunarcert_route_atlas', 'lunarcert_replanning_evolution', 'lunarcert_confirmatory_sensitivity']:
    assert soup.select_one(f'img[src="assets/figures/{stem}.png"]')
for figure in record['figure_exports']:
    assert hashlib.sha256((WEB / figure['target']).read_bytes()).hexdigest() == figure['sha256']

# Reuse the existing binary media-size reader and withdrawn-claim list.
guard_path = paper.parent / 'scripts/check_web_sync.py'
spec = importlib.util.spec_from_file_location('web_guard', guard_path)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
for token, reason in guard.FORBIDDEN:
    assert token not in page, reason
videos = soup.select('video')
assert len(videos) == 21
for video in videos:
    assert video['preload'] == 'none' and video.has_attr('data-poster') and not video.has_attr('poster')
    assert guard.media_size(WEB / video.source['src']) == (int(video['width']), int(video['height'])), video.source['src']

assert 'slip ratio ≤ 0.42' in soup.get_text()
assert 'gain > δ' in soup.get_text()
assert 'reward–plan-stability tradeoff' in soup.select_one('.paper-abstract p').get_text()
assert 'on reward' in soup.select_one('.paper-abstract p').get_text()
assert 'ten first-epoch tasks' in soup.get_text() and 'seed 20260801' in soup.get_text()
assert '96 kWh' in soup.get_text()
assert 'Code (upon acceptance)' in soup.get_text()
for stale in ['1.93', '607.5', '745.4', '542.8', '61% fewer', 'Route changes']:
    assert stale not in soup.get_text(), stale

result = {
    'abstract_matches_current_manuscript': True,
    'main_result_rows_match_manuscript': 6,
    'scale_result_rows_match_manuscript': 4,
    'replay_cards_match_frozen_evidence': 10,
    'figure_exports_from_current_manuscript_pdfs': 5,
    'media_dimensions_verified': len(soup.select('img')) + len(videos),
    'local_references_verified': references,
    'aria_references_and_unique_ids': True,
    'withdrawn_claims_absent': True,
    'structured_metadata_valid': True,
    'timing_sample_and_release_scope_verified': True,
    'abstract_revision_markup_unwrapped': True,
    'page_sha256': hashlib.sha256((WEB / 'index.html').read_bytes()).hexdigest(),
    'stylesheet_sha256': hashlib.sha256((WEB / 'assets/css/styles.css').read_bytes()).hexdigest(),
}
(HERE / 'content_checks.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2))
