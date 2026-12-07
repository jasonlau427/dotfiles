import { isAlias, parseDocument, visit } from "./vendor/yaml.js";

const invisible = /[\x00-\x08\x0b-\x1f\x7f-\x9f\u061c\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]/u;

function invalid(at, message) {
  throw new Error(`${at}: ${message}`);
}

function fields(value, allowed, at) {
  if (!(value instanceof Map)) invalid(at, "expected a mapping");
  for (const key of value.keys()) {
    if (!allowed.includes(key)) invalid(at, `unsupported key ${JSON.stringify(key)}`);
  }
}

function text(value, at, singleLine = false) {
  if (typeof value !== "string" || !value.trim()) invalid(at, "expected a nonempty string");
  if (invisible.test(value) || (singleLine && /[\n\t]/u.test(value))) {
    invalid(at, "contains unsupported control characters");
  }
  return value;
}

function root(value, parent, home, at) {
  const path = text(value, at, true);
  if (path.startsWith("/")) return path;
  if (path === "~" || path.startsWith("~/")) return `${home}${path.slice(1)}`;
  if (path.startsWith("~")) invalid(at, "only ~ and ~/… home paths are supported");
  const relative = path.replace(/^(?:\.\/)+/u, "");
  return relative && relative !== "." ? `${parent.replace(/\/$/u, "")}/${relative}` : parent;
}

function commands(value, at) {
  if (value === null) return [];
  if (Array.isArray(value)) return value.map((cmd, index) => text(cmd, `${at}[${index + 1}]`));
  return [text(value, at)];
}

export function parseProject(source, directory, home) {
  if (source.includes("<%")) invalid("YAML", "ERB is not supported");
  const doc = parseDocument(source, { strict: true, stringKeys: true, uniqueKeys: true });
  const problem = doc.errors[0] ?? doc.warnings[0];
  if (problem) invalid("YAML", problem.message);
  if (doc.directives.yaml.version !== "1.2") invalid("YAML", "only YAML 1.2 is supported");
  visit(doc, (_key, node) => {
    if (isAlias(node) || node?.anchor || node?.tag) invalid("YAML", "anchors, aliases and explicit tags are not supported");
  });
  const project = doc.toJS({ mapAsMap: true, maxAliasCount: 0 });
  fields(project, ["name", "root", "on_project_start", "on_project_exit", "pre_window", "windows"], "Project");
  const name = project.has("name") ? text(project.get("name"), "name", true) : null;
  const cwd = project.has("root") ? root(project.get("root"), directory, home, "root") : directory;
  const start = project.has("on_project_start") ? text(project.get("on_project_start"), "on_project_start") : null;
  const preWindow = project.has("pre_window") ? text(project.get("pre_window"), "pre_window") : null;
  const windows = project.get("windows");
  if (!Array.isArray(windows) || !windows.length) invalid("windows", "expected a nonempty list of named windows");
  const tabs = windows.map((item, index) => {
    const at = `windows[${index + 1}]`;
    if (!(item instanceof Map) || item.size !== 1) invalid(at, "expected exactly one window name");
    const [[key, value]] = item;
    const name = text(key, `${at} name`, true).trim();
    let folder = cwd;
    let panes;
    if (value instanceof Map) {
      fields(value, ["root", "panes"], at);
      if (value.has("root")) folder = root(value.get("root"), cwd, home, `${at}.root`);
      panes = value.has("panes") ? value.get("panes") : [null];
      if (!Array.isArray(panes) || !panes.length) invalid(`${at}.panes`, "expected a nonempty list of panes");
    } else {
      if (value !== null && typeof value !== "string") invalid(at, "expected a mapping, command string or null");
      panes = [value];
    }
    return {
      name,
      folder,
      panes: panes.map((pane, i) => [
        ...(preWindow ? [preWindow] : []),
        ...commands(pane, `${at}.panes[${i + 1}]`),
      ]),
    };
  });
  return { name, cwd, start, tabs, ignoredExit: project.has("on_project_exit") };
}
