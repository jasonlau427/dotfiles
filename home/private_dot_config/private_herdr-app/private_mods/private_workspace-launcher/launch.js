import { parseProject } from "./project.js";

const zsh = "/bin/zsh";
const env = "/usr/bin/env";
const macHerdr = "/Applications/Herdr.app/Contents/MacOS/Herdr";
const paneScript = `builtin cd -P -- "$1" || exit $?
shift
for _workspace_launcher_command in "$@"; do
  builtin eval -- "$_workspace_launcher_command"
done
exec /bin/zsh -li`;

function detail(result) {
  return (result.stderr.trim() || result.stdout.trim()).slice(0, 2000);
}

async function cliFor(exec, app, home) {
  const executable = (await exec("/bin/test", ["-x", macHerdr], { cwd: home })).code === 0 ? macHerdr : "herdr-app";
  return async (...args) => {
    let result;
    try {
      result = await exec(env, [`HERDR_APP_HOME=${app}`, executable, ...args], { cwd: home });
    } catch (error) {
      throw new Error(`Cannot reach the Herdr Desktop CLI: ${error.message}`);
    }
    if (result.code !== 0) throw new Error(detail(result) || `Herdr CLI exited ${result.code}`);
    const value = JSON.parse(result.stdout);
    if (!value || typeof value !== "object" || value.error) throw new Error(value?.error || "Invalid Herdr CLI response");
    return value;
  };
}

export async function previewWorkspace({ exec, readTextFile, cwd, home, app, space }) {
  if (!space) throw new Error("Open a terminal in a local Herdr space first.");
  if (space.machine !== null) throw new Error("Workspace Launcher only supports local Herdr spaces.");
  const git = await exec(env, ["LC_ALL=C", "/usr/bin/git", "-C", cwd, "rev-parse", "--show-toplevel"], { cwd: home });
  if (git.code !== 0 && !git.stderr.includes("not a git repository")) {
    throw new Error(`Cannot find the project folder: ${detail(git) || `git exited ${git.code}`}`);
  }
  const directory = git.code === 0 ? git.stdout.replace(/\n$/u, "") : cwd;
  const file = `${directory.replace(/\/$/u, "")}/.tmuxinator.yml`;
  let source;
  try {
    source = await readTextFile(file, { on: null });
  } catch (error) {
    throw new Error(`Cannot read ${file}: ${error.message}`);
  }
  if (source === null) throw new Error(`No .tmuxinator.yml found at ${file}`);
  let plan;
  try {
    plan = parseProject(source, directory, home);
  } catch (error) {
    throw new Error(`${file}\n${error.message}`);
  }
  const folders = [...new Set([plan.cwd, ...plan.tabs.map((tab) => tab.folder)])];
  const checked = await exec(zsh, ["-fc", `for dir in "$@"; do
    if [[ ! -d "$dir" || ! -x "$dir" ]]; then
      print -r -u2 -- "$dir"
      exit 1
    fi
  done`, "workspace-launcher", ...folders], { cwd: home });
  if (checked.code !== 0) throw new Error(`Working directory is missing or inaccessible: ${detail(checked)}`);
  const cli = await cliFor(exec, app, home);
  const state = await cli("ls");
  if (!state.spaces?.some((item) => item.id === space.id && item.machine === null)) {
    throw new Error("The selected local space is not available in this Herdr Desktop window.");
  }
  return { plan, file, space, cli };
}

function paneArgs(folder, commands) {
  return [zsh, "-lic", paneScript, "workspace-launcher", folder, ...commands];
}

export async function launchWorkspace({ plan, space, cli }, exec) {
  if (plan.start) {
    try {
      const result = await exec(zsh, ["-c", plan.start], { cwd: plan.cwd, on: null, timeout: 600_000 });
      if (result.code !== 0) {
        const output = detail(result);
        throw new Error(`exit ${result.code}${output ? `: ${output}` : ""}`);
      }
    } catch (error) {
      throw new Error(`on_project_start failed; no tabs were opened.\n${error.message}`);
    }
  }
  const created = [];
  const action = (name, args) => cli("do", name, JSON.stringify(args));
  for (const tab of plan.tabs) {
    let step = "tab";
    try {
      const first = tab.panes[0];
      const opened = await action("tab.new", {
        name: tab.name, space: space.id, folder: tab.folder, focus: false,
        ...(first.length ? { argv: paneArgs(tab.folder, first) } : {}),
      });
      if (typeof opened.tab !== "string") throw new Error("Herdr did not return a tab ID");
      created.push({ id: opened.tab, name: tab.name, panes: 1 });
      if (typeof opened.terminal !== "string") throw new Error("Herdr did not return a terminal ID");
      if (tab.panes.length === 1) continue;
      // tab.new returns a terminal ID; splitting by pane ID avoids chasing the user's focus.
      const layout = await cli("ls");
      const tabState = layout.spaces?.find((item) => item.id === space.id)?.tabs.find((item) => item.id === opened.tab);
      const anchor = tabState?.terminals.find((item) => item.terminal === opened.terminal)?.pane;
      if (typeof anchor !== "string") throw new Error("Cannot find the new tab's first pane");
      let pane = anchor;
      for (let i = 1; i < tab.panes.length; i++) {
        step = `pane ${i + 1}`;
        const split = await action("pane.split", { pane, direction: "down", argv: paneArgs(tab.folder, tab.panes[i]) });
        if (typeof split.pane !== "string") throw new Error("Herdr did not return a pane ID");
        pane = split.pane;
        created.at(-1).panes++;
      }
    } catch (error) {
      const done = created.map((item) => `${item.name} (${item.panes} pane${item.panes === 1 ? "" : "s"})`).join(", ") || "none confirmed";
      throw new Error(`Stopped at ${tab.name} (${step}).\n${error.message}\nOpened: ${done}. Check the tab bar before retrying.`);
    }
  }
  return created;
}
