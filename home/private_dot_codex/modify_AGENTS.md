{{- /* chezmoi:modify-template */ -}}
{{- $start := "<!-- BEGIN DOTFILES MANAGED -->" -}}
{{- $end := "<!-- END DOTFILES MANAGED -->" -}}
{{- $input := .chezmoi.stdin -}}
{{- $managed := includeTemplate "codex-agents.md" . | trim -}}
{{- $block := printf "%s\n%s\n%s" $start $managed $end -}}
{{- $starts := regexFindAll $start $input -1 | len -}}
{{- $ends := regexFindAll $end $input -1 | len -}}
{{- if and (eq $starts 0) (eq $ends 0) -}}
  {{- $matches := sub (len (splitList $managed $input)) 1 -}}
  {{- if eq $matches 1 -}}
    {{ replace $managed $block $input }}
  {{- else if gt $matches 1 -}}
    {{ fail "Codex AGENTS.md contains multiple copies of the managed instructions; review manually" }}
  {{- else -}}
    {{- if $input }}{{ $input }}{{ if not (hasSuffix "\n" $input) }}{{ "\n" }}{{ end }}{{ "\n" }}{{ end -}}
    {{ $block }}{{ "\n" }}
  {{- end -}}
{{- else if and (eq $starts 1) (eq $ends 1) (regexMatch `(?s)<!-- BEGIN DOTFILES MANAGED -->.*?<!-- END DOTFILES MANAGED -->` $input) -}}
  {{ regexReplaceAllLiteral `(?s)<!-- BEGIN DOTFILES MANAGED -->.*?<!-- END DOTFILES MANAGED -->` $input $block }}
{{- else -}}
  {{ fail "Codex AGENTS.md has mismatched dotfiles markers; review manually" }}
{{- end -}}
