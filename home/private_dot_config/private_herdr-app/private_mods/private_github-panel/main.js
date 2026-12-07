import { View, div, svg } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { checking, exec, theme } from "herdr";
import { parseAccounts } from "./accounts.js";

// Stored accounts, not environment tokens: switching changes gh's local default.
const gh = args => exec("env", ["-u", "GH_TOKEN", "-u", "GITHUB_TOKEN", "-u", "GH_ENTERPRISE_TOKEN", "-u", "GITHUB_ENTERPRISE_TOKEN", "gh", ...args]);

export default class GitHubPanel extends View {
  init(_props, cx) {
    this.accounts = [];
    this.loading = false;
    if (!checking()) this.refresh(cx);
  }

  refresh(cx) {
    if (this.loading) return;
    this.loading = true;
    cx.spawn(async cx => {
      try {
        const result = await gh(["auth", "status", "--json", "hosts"]);
        if (result.code !== 0) throw new Error(result.stderr.trim() || "Could not load GitHub accounts");
        this.accounts = parseAccounts(result.stdout);
        this.error = null;
      } catch (e) { this.error = String(e); }
      finally { this.loading = false; cx.notify(); }
    });
  }

  select(account, cx) {
    if (this.loading || account.active) return;
    this.loading = true;
    cx.notify();
    cx.spawn(async cx => {
      try {
        const result = await gh(["auth", "switch", "--hostname", account.host, "--user", account.login]);
        if (result.code !== 0) throw new Error(result.stderr.trim() || "Could not switch account");
        const status = await gh(["auth", "status", "--json", "hosts"]);
        if (status.code !== 0) throw new Error(status.stderr.trim() || "Could not refresh accounts");
        this.accounts = parseAccounts(status.stdout);
        this.error = null;
      } catch (e) { this.error = String(e); }
      finally { this.loading = false; cx.notify(); }
    });
  }

  render() {
    const t = theme();
    return v_flex().size_full().min_h(0).rounded(10).overflow_hidden().bg(t.background).border_1().border_color(t.border)
      .child(h_flex().h(42).flex_none().px(14).gap(8).items_center().border_b(1).border_color(t.border)
        .child(svg("mods/github-panel/github.svg").size(16).text_color(t.foreground))
        .child(div().font_semibold().text_color(t.foreground).child("GitHub accounts"))
        .child(div().flex_1())
        .child(div().id("github-refresh").px(8).py(4).rounded(6).cursor_pointer().text_size(12).text_color(t.muted)
          .hover(s => s.bg(t.hover)).on_click((_e, cx) => this.refresh(cx)).child("Refresh")))
      .child(v_flex().flex_1().min_h(0).overflow_y_scrollbar().p(8).gap(4)
        .when(Boolean(this.error), e => e.child(div().p(8).text_size(12).text_color(t.ansi1).child(this.error)))
        .when(!this.accounts.length && !this.error, e => e.child(div().p(8).text_size(12).text_color(t.dim)
          .child(this.loading ? "Loading accounts…" : "No accounts. Run gh auth login to add one.")))
        .children(this.accounts.map(account => h_flex().id(`github-${account.host}-${account.login}`).px(10).py(8).gap(8).items_center().rounded(7)
          .cursor_pointer().when(account.active, e => e.bg(t.selected)).hover(s => s.bg(t.hover))
          .on_click((_e, cx) => this.select(account, cx))
          .child(v_flex().flex_1().min_w(0)
            .child(div().truncate().text_size(13).text_color(t.foreground).child(account.login))
            .child(div().truncate().text_size(11).text_color(t.dim).child(account.host)))
          .child(div().text_size(11).text_color(account.active ? t.accent : t.dim)
            .child(account.active ? "Active" : account.state && account.state !== "success" ? String(account.state) : "Switch")))))
      .child(div().px(14).py(10).text_size(11).text_color(t.dim).child("Changes local gh default. GH_TOKEN and repo-specific settings may override it."));
  }
}
