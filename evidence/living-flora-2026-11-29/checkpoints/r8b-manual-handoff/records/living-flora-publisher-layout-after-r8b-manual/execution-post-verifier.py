"""Strict retained R8 post proof; no live execution-root or asset reads.

The original preparation/READY reader remains frozen. A small append-only
envelope retains missing ignored-input observations and package/ticket text.
"""
from __future__ import annotations
import datetime, hashlib, json, re
from pathlib import Path
import living_flora_native_execution_layout_r8 as original

TICKET_POLICY = {'normal_original_private_pulls': True,
    'initial_head': '65dde8f62bfeaa7b571509458cdc0da8c5a850d4',
    'initial_canonical_ticket_count': 3737, 'requires_T3866_state': 'review',
    'requires_T3866_pr': 2500, 'all_tickets_unchanged_claimed': False}

def verify(candidate, native, post_binding):
    need, doc, bind = original.require, original.document, original.bound
    self_binding = candidate.get('execution_post_verifier')
    need(self_binding == original.ref(__file__), 'candidate must bind exact reviewed execution post verifier')
    need(candidate.get('ticket_snapshot_policy') == TICKET_POLICY, 'candidate must declare original private ticket-pull policy')
    envelope = doc(post_binding)
    need(envelope.get('schema') == 'living-flora-native-execution-post-envelope/v1' and
         envelope.get('complete') is True, 'missing append-only post envelope')
    dependencies = {}
    def retained(row):
        path=bind(row);dependencies[(str(path),row['sha256'])]={'path':str(path),'sha256':row['sha256']}
        return path
    def data(row):
        retained(row);return doc(row)
    def when(text):
        value=datetime.datetime.fromisoformat(text.replace('Z','+00:00'))
        need(value.tzinfo is not None,'proof UTC must include timezone');return value
    retained(self_binding);retained(post_binding)
    layout=data(candidate['execution_layout']);post=data(envelope['underlying_post'])
    need(envelope['layout']==candidate['execution_layout'] and
         envelope['native_qualification']==original.ref(native), 'envelope source/Native binding mismatch')
    # This frozen reader verifies full GitT/source equality and original post chronology.
    need(Path(original.__file__).resolve()==Path(layout['verifier']['path']).resolve(), 'wrong original reader module')
    retained(layout['verifier']);retained(layout['helper']);retained(post['helper'])
    proof=original.verify(candidate,native,envelope['underlying_post'])
    q=data(original.ref(native))
    need(when(post['created_utc']) <= when(envelope['observations_started_utc']) <=
         when(envelope['created_utc']), 'ignored-input observation chronology mismatch')
    need(q['execution_layout_reader']==layout['verifier'] and
         q['execution_environment']==layout['execution_environment']==original.ENVIRONMENT and
         q.get('no_prior_native_parts_inherited') is True, 'R8 reader/environment/fresh-source mismatch')
    controller={'path':q['controller_file'],'sha256':q['controller_sha256']};retained(controller)
    need(Path(controller['path'])==original.W/'run_living_flora_native_r8.py', 'wrong Native controller family')
    ready=q['execution_layout_ready']
    need(ready.get('complete') is True and ready.get('live_epoch_guard') is True and
         ready['layout']==candidate['execution_layout'] and ready['before']==layout['before'] and
         ready['manual_root']==layout['manual_root'] and ready['execution_root']==layout['execution_root'] and
         ready['publication_root']==layout['publication_root'] and
         ready['head_before_commit']==candidate['head_before_commit'] and
         ready['candidate_tree']==candidate['candidate_tree'] and ready['branch']==candidate['branch'] and
         ready['execution_environment']==original.ENVIRONMENT, 'initial READY provenance mismatch')
    need(q['execution_layout_ready_after']==ready, 'final READY differs')
    # The controller rounds elapsed seconds to 0.01 s; allow 20 ms only when
    # reconstructing a start from its UTC finish and that rounded duration.
    first_start=min(when(row['utc'])-datetime.timedelta(seconds=row['seconds']) for row in q['parts'])
    need(when(layout['created_utc'])<=when(candidate['created_utc']) and
         when(candidate['created_utc'])<=first_start+datetime.timedelta(milliseconds=20),
         'R8 candidate must be created after READY and before its fresh Native')
    for row in q['parts']:
        part=row['part'];a,b=map(int,part.split('/'))
        need(b in (8,16,32) and 1<=a<=b and row['command']==['bash','tools/check.sh','--part',part], 'wrong original Native command')
        need(row['execution_layout_reader']==layout['verifier'] and
             row['execution_environment']==original.ENVIRONMENT and row.get('no_prior_native_parts_inherited') is True and
             row['execution_layout_ready_before']==ready and row['execution_layout_ready_after']==ready,
             'part READY/reader/environment/fresh provenance mismatch')
        need(isinstance(row['seconds'],(int,float)) and row['seconds']>=0 and
             when(row['utc'])-datetime.timedelta(seconds=row['seconds'])>=when(layout['created_utc']) and
             when(row['utc'])<=when(q['utc']), 'Native part predates prepared layout')
        expected=original.W/'living-flora-native-r8'/f'part{a}of{b}.log'
        need(Path(row['log'])==expected, 'old/other Native log cannot be inherited')
        retained({'path':str(expected),'sha256':row['log_sha256']})
        raw=original.ref(expected.with_suffix('.json'));need(data(raw)==row,'actual perpart record differs from qualification')
    before=data(layout['before']);after=data(post['after'])
    # Retain the thin in-place transition and the frozen R7 input history as
    # source-layout evidence, never as R8 Native coverage.
    retained(layout['prior_layout']);retained(layout['prior_reader'])
    transition=data(layout['transition']);retained(transition['intent'])
    retained(transition['retired_private_files']);retained(transition['negative_native'])
    for group in (data(transition['before']),data(transition['after'])):
        for row in group.values():retained(row)
    prior_layout=data(layout['prior_layout']);retained(prior_layout['helper'])
    retained(prior_layout['before'])
    for row in data(prior_layout['before']).values():retained(row)
    initial_ticket_text=candidate.get('ticket_before_text');retained(initial_ticket_text)
    need(envelope['ticket_copies']['before']['sha256']==initial_ticket_text['sha256'],
         'envelope initial ticket text differs from pre-Native retained copy')
    for group in (before,after):
        for row in group.values():retained(row)
    runtime=data(layout['runtime_inventory'])
    need(post['runtime_inventory']==layout['runtime_inventory'] and runtime, 'runtime inventory missing/changed')
    for row in runtime.values():
        need(row['mode'] in ('100644','100755') and row['nlink']==1 and
             re.fullmatch('[0-9a-f]{64}',row['sha256']) is not None,'invalid private runtime inventory')
    copies=envelope['runtime_package_copies']
    need(set(copies)=={str(Path(r['path']).relative_to(original.SUPPORT/'node_modules')) for r in layout['runtime_packages']}, 'runtime package copy set differs')
    for row in layout['runtime_packages']:
        rel=str(Path(row['path']).relative_to(original.SUPPORT/'node_modules'))
        copy=copies[rel];p=retained(copy)
        need(copy['sha256']==row['sha256']==runtime[rel]['sha256'],'runtime package metadata mismatch')
        package=json.loads(p.read_text());need(package.get('name') and package.get('version'),'runtime package version absent')
    ticket_inventories={}
    for label,binding in [('before',layout['tickets_before']),('after',post['tickets_after'])]:
        tickets=data(binding)
        ticket_inventories[label]=tickets
        need(original.tree_oid(tickets['git_entries'])==tickets['tree'] and
             set(tickets['git_entries'])==set(tickets['files']), 'canonical ticket inventory incomplete')
        need(tickets['root']==(layout['tickets_before_root'] if label=='before' else str(original.EXECUTION/'chicago/4d/tickets')) and
             tickets['canonical_ticket_count']==sum(Path(n).name.startswith('T-') and n.endswith('.md') for n in tickets['git_entries']),
             'canonical ticket root/count mismatch')
        for name,want in tickets['git_entries'].items():
            need(all(tickets['files'][name][k]==want[k] for k in ('mode','oid','bytes')), 'ticket Git bytes/mode mismatch')
        if label=='before':need(tickets['head']==layout['canonical_ticket_head']==TICKET_POLICY['initial_head'] and
            tickets['canonical_ticket_count']==layout['canonical_ticket_count']==TICKET_POLICY['initial_canonical_ticket_count'],
            'initial canonical ticket snapshot mismatch')
        matches=[n for n in tickets['files'] if Path(n).name.startswith('T-3866-') and n.endswith('.md')]
        need(len(matches)==1,'T3866 inventory ambiguous')
        ticket_copy=envelope['ticket_copies'][label];p=retained(ticket_copy)
        need(ticket_copy['sha256']==tickets['files'][matches[0]]['sha256'],'retained ticket text differs')
        text=p.read_text()
        need(all(re.search(pattern,text,re.M) for pattern in ('^id: T-3866$','^state: review$','^pr: 2500$')),'T3866 before/after is not review/PR2500')
    manifest_path=retained(envelope['recovery_manifest']);manifest=json.loads(manifest_path.read_text())
    manifest_name='chicago/4d/docs/RESEARCH/glessner-v4-recovery/manifest.json'
    for row in (before['manual'],before['execution'],after['manual'],after['execution']):
        inv=data(row)
        need(inv['files'][manifest_name]['sha256']==envelope['recovery_manifest']['sha256'],'retained recovery manifest differs from source GitT')
    observed=envelope['ignored_assets_after'];need(set(observed)==set(layout['recovery_outputs']) and len(observed)==3,'wrong ignored packaged outputs')
    for name,baseline in layout['recovery_outputs'].items():
        expected=manifest['files'][name]
        need(baseline['sha256']==expected['sha256'],'READY ignored input differs from committed package')
        for label,root in [('manual',original.MANUAL),('execution',original.EXECUTION)]:
            actual=observed[name][label]
            need(actual['path']==str(root/'chicago/4d'/name) and actual['sha256']==baseline['sha256'] and
                 actual['bytes']==expected['bytes'] and actual['mode']=='100644','ignored packaged input changed after Native')
        need(observed[name]['manual']['permissions']==observed[name]['execution']['permissions'],'ignored input modes differ across RO view')
    old,new=ticket_inventories['before'],ticket_inventories['after']
    changed=[n for n in sorted(set(old['files'])|set(new['files']))
        if tuple(old['files'].get(n,{}).get(k) for k in ('mode','oid','sha256','bytes'))!=
           tuple(new['files'].get(n,{}).get(k) for k in ('mode','oid','sha256','bytes'))]
    transition={'before':{k:old[k] for k in ('head','tree','canonical_ticket_count')},
        'after':{k:new[k] for k in ('head','tree','canonical_ticket_count')},'changed_files':changed,
        'normal_original_private_pulls_permitted':True,'all_tickets_unchanged_claimed':False}
    return {**proof,'post':post_binding,'underlying_post':envelope['underlying_post'],
        'execution_post_verifier':self_binding,'runtime_and_ticket_inventory_revalidated':True,
        'ticket_snapshot_transition':transition,'inferred_part_start_rounding_tolerance_seconds':0.02,
        'ignored_packaged_assets_before_after_verified':True,'no_prior_native_parts_inherited':True,
        'retained_dependencies':[dependencies[k] for k in sorted(dependencies)]}
