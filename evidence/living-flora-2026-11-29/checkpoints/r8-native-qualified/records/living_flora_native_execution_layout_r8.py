"""Thin R8 layout on the existing disposable R7 root; stock source is unchanged."""
from __future__ import annotations
import importlib.util
from pathlib import Path
import living_flora_native_execution_layout as prior

W, MANUAL, EXECUTION, SUPPORT = prior.W, prior.MANUAL, prior.EXECUTION, prior.SUPPORT
HEAD, TREE, BRANCH, ASSETS = prior.HEAD, prior.TREE, prior.BRANCH, prior.ASSETS
require, digest, ref, bound, document = prior.require, prior.digest, prior.ref, prior.bound, prior.document
git_env, git, identity, mount_row = prior.git_env, prior.git, prior.identity, prior.mount_row
tree_oid, check_inventory = prior.tree_oid, prior.check_inventory
ENVIRONMENT = {'NODE_PATH': str(SUPPORT/'node_modules'), 'TMPDIR': '/tmp/living-flora-native-tmp-r8'}
LAYOUT = W/'living-flora-native-source-r8-layout.json'
POST = W/'living-flora-native-source-r8-post.json'
READONLY_PREFIXES = ('chicago/4d/assets', 'chicago/4d/docs', 'chicago/reference', 'site-films',
    'chicago/pre_fire_v1', 'chicago/postfire_1870s_v1', 'chicago/prairie_1904_v1',
    'site/prairie-1904', 'site/rebuilding-1870s')
NEW_READONLY_PREFIXES = READONLY_PREFIXES[1:]

def check_mounts(rows, live=False):
    require(set(rows)==set(READONLY_PREFIXES),'thin layout read-only prefix set differs')
    for name,row in rows.items():
        require(row['target']==str(EXECUTION/name) and row['source']==str(MANUAL/name) and
                row['filesystem']=='fuse.bindfs' and 'ro' in row['options'].split(','),
                'thin shared input is not an actual OS read-only mount: '+name)
        if live:require(mount_row(EXECUTION/name)==row,'thin read-only mount epoch changed: '+name)

def verify_ready(candidate, binding=None):
    binding=binding or candidate.get('execution_layout');q=document(binding)
    require(q.get('schema')=='living-flora-native-execution-layout/v1' and q.get('complete') is True and
            q.get('execution_layout_revision')=='r8-thin-in-place','thin layout not ready')
    require(q['verifier']==ref(__file__) and q['prior_reader']==ref(prior.__file__),'thin readiness reader changed')
    bound(q['helper']);bound(q['transition']);bound(q['before']);bound(q['tickets_before'])
    require(candidate['candidate_tree']==q['candidate_tree']==TREE and
            candidate['head_before_commit']==q['head_before_commit']==HEAD and
            candidate['base']==q['base']==HEAD and candidate['branch']==q['branch']==BRANCH,
            'thin candidate identity mismatch')
    require(q['manual_root']==str(MANUAL) and q['execution_root']==str(EXECUTION) and
            q['publication_root']==str(EXECUTION/'site/4d') and q['execution_environment']==ENVIRONMENT,
            'thin execution roots/environment mismatch')
    # Reuse the frozen R7 cheap private-Git/runtime/publication/asset guard. The
    # new receipt adds all eight newly shared input epochs and the R8 namespace.
    old=prior.verify_ready(candidate,q['prior_layout']);check_mounts(q['readonly_mounts'],live=True)
    require(q['assets_mount']==q['readonly_mounts'][ASSETS] and
            q['assets_mount']==document(q['prior_layout'])['assets_mount'],'original asset epoch changed')
    return {**old,'layout':binding,'before':q['before'],'execution_environment':ENVIRONMENT,
        'execution_layout_revision':'r8-thin-in-place','transition':q['transition'],
        'readonly_mounts':q['readonly_mounts'],'no_prior_native_parts_inherited':True}

def verify(candidate, native, post_binding):
    """Retained proof only: later canonical changes do not read the live R8 views."""
    proof=prior.verify(candidate,native,post_binding)
    q=document(candidate['execution_layout']);post=document(post_binding)
    require(q.get('execution_layout_revision')=='r8-thin-in-place' and
            q['verifier']==ref(__file__) and q['prior_reader']==ref(prior.__file__), 'wrong thin proof readers')
    check_mounts(q['readonly_mounts']);check_mounts(post['readonly_mounts'])
    require(q['readonly_mounts']==post['readonly_mounts'],'thin read-only input epochs changed during Native')
    transition=document(q['transition'])
    require(transition.get('complete') is True and transition['candidate_tree']==TREE and
            transition['retired_only_prefixes']==list(NEW_READONLY_PREFIXES) and
            transition['before']==q['pre_transition_before'] and
            transition['after']==q['before'] and transition['readonly_mounts']==q['readonly_mounts'],
            'thin transition proof mismatch')
    bound(transition['retired_private_files']);bound(transition['helper']);bound(q['prior_layout'])
    return {**proof,'execution_layout_revision':'r8-thin-in-place','transition':q['transition'],
        'readonly_mounts':q['readonly_mounts'],'execution_environment':ENVIRONMENT,
        'retired_private_prefixes_only':list(NEW_READONLY_PREFIXES)}
