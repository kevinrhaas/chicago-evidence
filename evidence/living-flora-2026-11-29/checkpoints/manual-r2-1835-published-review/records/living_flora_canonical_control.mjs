// Prepared functions.exec orchestration; not a Node program and not auto-executed.
// Before use, root supplies the actual post-manual-Native/commit/preflight/PR/lap
// configuration file. No PR number, run ID or previous-topic head is hardcoded.
const configPath = '/workspace/work/living-flora-canonical-control-options.json';
const base = '/workspace/work/';
const quote = s => "'" + String(s).replace(/'/g, "'\\''") + "'";
async function command(args, max = 1800) {
  let result = await tools.exec_command({cmd: args.map(quote).join(' '), workdir: base, yield_time_ms: 1000, max_output_tokens: max});
  let output = result.output;
  while (result.session_id) {
    result = await tools.write_stdin({session_id: result.session_id, chars: '', yield_time_ms: 1000, max_output_tokens: max});
    output += result.output;
  }
  if (result.exit_code !== 0) throw Error(output.slice(-4500));
  return JSON.parse(output.trim());
}
const handoff = (cmd, ...args) => command(['python3', base + 'living_flora_canonical_handoff.py', cmd, '--execute', ...args]);
const watch = (cmd, ...args) => command(['python3', base + 'living_flora_canonical_watch.py', cmd, '--execute', ...args]);
// Config reads are local only; Python helpers validate every actual state.
const config = await command(['python3', '-c', 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))))', configPath]);
let requestPath = config.request.startsWith('/') ? config.request : base + config.request;
const artifactFolder = config.evidence_dir.startsWith('/') ? config.evidence_dir : base + config.evidence_dir;
async function capture(textValue, label, suffix = '.json') {
  const file = artifactFolder + '/toolinput-' + label + '-' + Date.now() + suffix;
  // Small shell arguments preserve all provided decoded text without trimming,
  // shell substitution, argument-size overflow, or splitting Unicode pairs.
  const chars = Array.from(textValue);
  if (!chars.length) await handoff('write-capture', '--request', requestPath, '--file', file, '--text-json', '""');
  for (let i = 0; i < chars.length; i += 12000) {
    const args = ['--request', requestPath, '--file', file, '--text-json', JSON.stringify(chars.slice(i, i + 12000).join(''))];
    if (i) args.push('--append');
    await handoff('write-capture', ...args);
  }
  return file;
}
async function recordTool(kind, result) {
  const file = await capture(JSON.stringify(result), kind);
  await handoff('record-tool', '--request', requestPath, '--kind', kind, '--file', file);
  return file;
}
async function restoreDraft() {
  const guard = await handoff('begin-draft', '--request', requestPath);
  if (!guard.already_draft) {
    const result = await tools.mcp__codex_apps__github_convert_pull_request_to_draft(guard.tool);
    await recordTool('draft', result);
    if (result.isError) throw Error('Draft mutation returned an error; inspect retained result and actual PR');
  }
}
// Set resume_only:true in the external configuration after an interrupted call.
// A persisted attempted POST is observed only; it is never repeated here.
let prepared = config.resume_only === true;
try {
  if (!config.resume_only) {
    const intent = await handoff('prepare', '--config', configPath);
    requestPath = intent.request;
    prepared = true;
    const args = await handoff('begin-ready', '--request', requestPath);
    const ready = await tools.mcp__codex_apps__github_mark_pull_request_ready_for_review(args);
    await recordTool('ready', ready);
    if (ready.isError) throw Error('Ready mutation returned an error; restore/inspect actual state');
    notify(await handoff('dispatch', '--request', requestPath));
  }
  for (let cycle = 0; cycle < 360; cycle++) {
    const result = await watch('observe', '--request', requestPath);
    if (result.action === 'restore_draft') { await restoreDraft(); continue; }
    if (result.action === 'reacquire') {
      notify(await watch('reacquire', '--request', requestPath));
      continue; // Final observation/snapshot still checks every original log.
    }
    if (result.action === 'retain_job_logs') {
      for (const jobId of result.job_ids) {
        const raw = await tools.mcp__codex_apps__github_fetch_workflow_job_logs({repo_full_name: 'kevinrhaas/chicago', job_id: jobId});
        const toolFile = await capture(JSON.stringify(raw), 'job-' + jobId + '-tool');
        const supplied = [];
        if (typeof raw.structuredContent?.content === 'string') supplied.push(raw.structuredContent.content);
        for (const block of raw.content ?? []) if (block.type === 'text' && typeof block.text === 'string') {
          try {
            const decoded = JSON.parse(block.text);
            if (typeof decoded.content === 'string') supplied.push(decoded.content);
            if (typeof decoded.structuredContent?.content === 'string') supplied.push(decoded.structuredContent.content);
          } catch {
            if (/^\d{4}-\d\d-\d\dT[0-9:.]+Z /m.test(block.text) && block.text.includes('##[group]')) supplied.push(block.text);
          }
        }
        const distinct = [...new Set(supplied)];
        if (raw.isError || distinct.length !== 1) throw Error('Actual original job-log content unavailable/ambiguous; inspect retained wrapper');
        const content = distinct[0];
        const logFile = await capture(content, 'job-' + jobId, '.log');
        await watch('retain-log', '--request', requestPath, '--job-id', String(jobId), '--file', logFile, '--tool-file', toolFile);
      }
      continue;
    }
    if (result.action === 'complete') {
      if (result.outcome === 'head_changed_reclaimed') {
        text(await watch('finalize', '--request', requestPath, '--snapshot', config.completed_snapshot));
      } else text(result);
      break;
    }
    if (result.action === 'stop' || result.action === 'reconcile') { notify(result); await restoreDraft(); break; }
    if (cycle % 2 === 0) notify(result);
    await new Promise(resolve => setTimeout(resolve, 10000));
    if (cycle === 359) { await restoreDraft(); text({paused: true, request: requestPath, instruction: 'Resume the same intent; never dispatch another uncertain POST.'}); }
  }
} catch (error) {
  // Any controller failure after readiness fails closed by drafting the same PR.
  // This may make a queued canonical run stop without a push; evidence remains.
  if (prepared) {
    try { await restoreDraft(); } catch (draftError) { notify({draft_restore_error: String(draftError), request: requestPath}); }
  }
  throw error;
}
