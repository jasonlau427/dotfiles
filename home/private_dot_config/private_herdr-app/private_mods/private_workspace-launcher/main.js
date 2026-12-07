import { View, div } from "gpui-kit";
import { Button, h_flex, v_flex } from "gpui-base";
import { appHome, checking, closeOverlay, exec, focused, home, props, readTextFile, run, spaces, theme } from "herdr";
import { launchWorkspace, previewWorkspace } from "./launch.js";

function visible(text) {
  return String(text).replace(/[\x00-\x08\x0b-\x1f\x7f-\x9f\u061c\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]/gu,
    (ch) => `\\u${ch.charCodeAt(0).toString(16).padStart(4, "0")}`);
}

export default class WorkspaceLauncher extends View {
  init(_props, cx) {
    this.state = "loading";
    this.cancelFocus = cx.focus_handle();
    this.cancelFocus.focus();
    if (checking()) return;
    const space = spaces().find((item) => item.active);
    const terminal = focused();
    const cwd = (terminal?.space === space?.id && terminal?.cwd) || space?.folder || home();
    cx.spawn(async (cx) => {
      try {
        this.preview = await previewWorkspace({ exec, readTextFile, cwd, home: home(), app: appHome(), space });
        this.state = "ready";
      } catch (error) {
        this.state = "error";
        this.error = error.message;
      }
      cx.notify();
    });
  }

  close() {
    const id = props().overlay;
    if (id) closeOverlay(id);
  }

  launch(cx) {
    if (this.state !== "ready") return;
    this.state = "running";
    const preview = this.preview;
    cx.notify();
    cx.spawn(async (cx) => {
      try {
        const tabs = await launchWorkspace(preview, exec);
        this.state = "done";
        this.notice = `Opened ${tabs.length} tab${tabs.length === 1 ? "" : "s"}. See each pane for command output.`;
        if (tabs.length) run("tab.select", { id: tabs[0].id });
        this.close();
      } catch (error) {
        this.state = "error";
        this.error = error.message;
      }
      cx.notify();
    });
  }

  render(cx) {
    const t = theme();
    const label = (value) => div().text_size(12).text_color(t.muted).child(visible(value));
    const title = (value) => div().text_size(13).font_semibold().child(visible(value));
    const script = (value) => div().min_w(0).text_size(12).font_family("Menlo").whitespace_normal().child(JSON.stringify(value));
    const button = (id, value, color, action) => Button.new(id).px(12).py(7).rounded(6).bg(color)
      .focus((style) => style.border_1().border_color(t.foreground)).accessibility_label(value).on_click(action).child(value);
    const body = v_flex().id("workspace-preview").flex_1().min_h(0).overflow_y_scrollbar().p(16).gap(12);
    const preview = this.preview;
    if (preview) {
      const { plan, file, space } = preview;
      body.child(v_flex().gap(3)
        .child(title(`${plan.name ? `${plan.name} → ` : ""}${space.name}`))
        .child(label(file))
        .child(label("Commands are shown as quoted strings. Review them before running.")));
      if (plan.ignoredExit) body.child(v_flex().gap(4).p(10).rounded(6).bg(t.raised)
        .child(title("Warning: on_project_exit will be ignored"))
        .child(label("It will not run when this workspace closes; services may keep running.")));
      if (plan.start) body.child(v_flex().gap(4).p(10).rounded(6).bg(t.raised)
        .child(title("Before opening tabs · on_project_start")).child(label(plan.cwd)).child(script(plan.start)));
      for (const [tabIndex, tab] of plan.tabs.entries()) {
        body.child(v_flex().gap(6).p(10).rounded(6).bg(t.raised)
          .child(title(`${tabIndex + 1}. ${tab.name}`)).child(label(tab.folder))
          .children(tab.panes.map((commands, index) => v_flex().gap(3)
            .child(label(`Pane ${index + 1}${commands.length ? "" : " · shell only"}`))
            .children(commands.map(script)))));
      }
    }
    if (this.state === "loading") body.child(label("Reading .tmuxinator.yml…"));
    if (this.state === "error") body.child(v_flex().gap(4).p(10).rounded(6).bg(t.raised)
      .child(title("Cannot launch workspace"))
      .children(visible(this.error).split("\n").map((line) => div().text_size(12).child(line))));
    const footer = h_flex().flex_none().h(52).px(16).gap(8).items_center().border_t(1).border_color(t.border)
      .child(div().flex_1().child(label(this.state === "running" ? "Launching workspace…" : this.notice ?? "")));
    if (this.state !== "running") footer.child(button("workspace-close", this.state === "ready" ? "Cancel" : "Close", t.raised, () => this.close())
      .track_focus(this.cancelFocus).tab_index(0));
    if (this.state === "ready") footer.child(button("workspace-run", "Run", t.accent, (_event, cx) => this.launch(cx))
      .tab_index(1).text_color(t.accent_foreground ?? t.solid_foreground));
    return v_flex().size_full().min_h(0).rounded(8).bg(t.surface).text_color(t.foreground)
      .child(div().px(16).py(12).font_semibold().border_b(1).border_color(t.border).child("Workspace Launcher"))
      .child(body).child(footer);
  }
}
