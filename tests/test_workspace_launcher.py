#!/usr/bin/env python3
"""Exercise the staged Workspace Launcher without opening Herdr tabs."""
import shutil
import subprocess
from pathlib import Path

node = shutil.which('node')
if not node:
    raise SystemExit('Node.js is required to test Workspace Launcher')
mod = Path(__file__).resolve().parents[1] / 'home/private_dot_config/private_herdr-app/private_mods/private_workspace-launcher'
# The staged vendor directory has a chezmoi prefix, so test a rendered copy.
import tempfile
with tempfile.TemporaryDirectory(prefix='workspace-launcher-test-') as tmp:
    root = Path(tmp)
    for name in ('project.js', 'launch.js'):
        shutil.copyfile(mod / name, root / name)
    shutil.copytree(mod / 'private_vendor', root / 'vendor')
    (root / 'package.json').write_text('{"type":"module"}')
    script = r'''
import assert from 'node:assert/strict';
import { parseProject } from './project.js';
import { previewWorkspace, launchWorkspace } from './launch.js';
const source = `name: Demo\nroot: .\non_project_start: echo prepare\npre_window: echo setup\nwindows:\n  - Editor:\n      panes:\n        - echo one\n        - echo two\n`;
const parsed = parseProject(source, '/project', '/home/test');
assert.equal(parsed.tabs[0].panes.length, 2);
assert.deepEqual(parsed.tabs[0].panes[0], ['echo setup', 'echo one']);
assert.throws(() => parseProject('windows: &x []', '/project', '/home/test'), /anchors|aliases/);
const calls = [];
const space = {id: 'space-1', machine: null};
const exec = async (command, args) => {
  calls.push([command, args]);
  if (command === '/bin/test') return {code: 1, stdout: '', stderr: ''};
  if (command === '/usr/bin/env' && args.includes('/usr/bin/git')) return {code: 0, stdout: '/project\n', stderr: ''};
  if (command === '/usr/bin/env' && args.includes('herdr-app')) {
    if (args.includes('ls')) return {code: 0, stderr: '', stdout: JSON.stringify({spaces: [{...space, tabs: [{id:'tab-1', terminals:[{terminal:'term-1', pane:'pane-1'}]}]}]})};
    if (args.includes('tab.new')) return {code: 0, stderr: '', stdout: JSON.stringify({tab:'tab-1', terminal:'term-1'})};
    if (args.includes('pane.split')) return {code: 0, stderr: '', stdout: JSON.stringify({pane:'pane-2'})};
  }
  return {code: 0, stdout: '', stderr: ''};
};
const preview = await previewWorkspace({exec, readTextFile: async () => source, cwd:'/project', home:'/home/test', app:'/app', space});
assert.equal(preview.file, '/project/.tmuxinator.yml');
assert.equal(calls.some(([,args]) => args.includes('tab.new')), false);
const tabs = await launchWorkspace(preview, exec);
assert.deepEqual(tabs, [{id:'tab-1', name:'Editor', panes:2}]);
assert.equal(calls.filter(([,args]) => args.includes('tab.new')).length, 1);
assert.equal(calls.filter(([,args]) => args.includes('pane.split')).length, 1);
await assert.rejects(() => previewWorkspace({exec, readTextFile: async () => source, cwd:'/project', home:'/home/test', app:'/app', space:{...space, machine:'remote'}}), /local/);
'''
    subprocess.run([node, '--input-type=module', '-e', script], cwd=root, check=True)
print('Workspace Launcher: parse, preview, simulated launch and remote rejection passed')
