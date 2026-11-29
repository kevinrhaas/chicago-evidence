"""Resume bounded current-source captures without duplicating an active case."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import time

from tree_refinement_h3_source import W, load

p = load()

def capture(args, seasons=None):
    year, viewport, tier = args[:3]
    suffix = '-street-entrance' if args[3:] == ['street_entrance'] else ''
    case = f'{year}-{viewport}-{tier}{suffix}'
    folder = (W/'tree-refinement-h3-visual-parts'/case/'-'.join(seasons)) if seasons else (W/'tree-refinement-h3-current-visuals'/case)
    receipt = folder/'receipt.json'
    if folder.exists() and not receipt.exists():
        # A previously started foreground call can survive a tool reconnection.
        # Observe its real receipt; never launch a second writer into its folder.
        print('Observing already started capture:', folder, flush=True)
        deadline = time.monotonic()+650
        while not receipt.exists() and time.monotonic()<deadline:
            time.sleep(5)
        assert receipt.exists(), ('existing capture produced no receipt', str(folder))
    if not receipt.exists():
        env = dict(os.environ)
        if seasons:
            env['TREE_REFINEMENT_QA_SEASONS'] = ','.join(seasons)
        else:
            env.pop('TREE_REFINEMENT_QA_SEASONS', None)
        print('Starting capture:', case, seasons or 'all seasons', flush=True)
        subprocess.run(['python','-u','run_tree_refinement_h3_visual.py',*args], cwd=W, env=env, check=True)
    r = json.loads(receipt.read_text())
    assert r['complete'] and r['exit_code']==0 and not r['timed_out'], str(folder)
    assert r['head']==p['head'] and r['source_tree']==p['tree'], str(folder)
    print('Complete:', case, seasons or 'all seasons', r['elapsed_s'], flush=True)

# The heavy desktop stays quiet and uses the original two-season partitions.
capture(['1904','desktop','full'], ['summer','spring'])
capture(['1904','desktop','full'], ['fall','winter'])
combined = W/'tree-refinement-h3-current-visuals/1904-desktop-full/receipt.json'
if not combined.exists():
    subprocess.run(['python','-u','combine_tree_refinement_h3_split_visual.py','1904','desktop','full'], cwd=W, check=True)

cases = [
    ['1871','desktop','full'], ['1871','mobile','full'],
    ['1812','desktop','full'], ['1812','mobile','full'],
    ['1835','desktop','full'], ['1835','mobile','full'],
    ['1904','mobile','full'], ['1871','desktop','full','street_entrance'],
    ['1871','mobile','full','street_entrance'],
]
for start in range(0,len(cases),2):
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(capture,c) for c in cases[start:start+2]]
        errors = []
        for future in concurrent.futures.as_completed(futures):
            try:
                future.result()
            except Exception as error:
                errors.append(error)
        assert not errors, errors
subprocess.run(['python','-u','qualify_tree_refinement_h3_visuals.py'], cwd=W, check=True)
print('COMPLETE: 40 fresh source-bound seasonal views; manual inspection remains.', flush=True)
