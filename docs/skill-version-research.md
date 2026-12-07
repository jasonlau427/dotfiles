# Skill version research

`docs/skill-sources.md` preserves the commits actually recorded by the local lock. Missing commits stay marked `-`; do not treat a later upstream comparison as original installation history.

## pstack

Read-only comparison against GitHub `backnotprop/pstack` commit `c3fd8951cf011a176f0885005688110bc66e4f8d` found that every currently installed local file for each of these 23 skills has a byte-identical counterpart at the path in that commit:

`bro`, `correct`, `create-formal-verification-skill`, `create-verification-skill`, `in-your-own-words`, `interrogate`, `ketchup`, `ketchup-video`, `maintain-formal-verification-skill`, `maintain-verification-skill`, `make-bot-ui`, `principle-encode-lessons-in-structure`, `principle-exhaust-the-design-space`, `principle-experience-first`, `principle-guard-the-context-window`, `principle-laziness-protocol`, `principle-migrate-callers-then-delete-legacy-apis`, `principle-never-block-on-the-human`, `principle-outcome-oriented-execution`, `principle-redesign-from-first-principles`, `principle-subtract-before-you-add`, `tdd`, `typescript-best-practices`.

This is **not** an exact directory match: the upstream directories also contain files absent locally, commonly `agents/openai.yaml`. It does not prove which commit originally installed the skill, and no installer was run. The other 35 locally locked pstack skills had at least one missing or different local file compared with that commit. Do not automatically replace them with upstream HEAD.

## Earlier pstack snapshot

A further read-only comparison against `backnotprop/pstack` commit `97de40dcca2fa396124c3e70a1d8cc28005f60a3` found that all locally present files in 54 of the 58 locked pstack skills match corresponding files in that snapshot. The remaining four are `how`, `poteto-mode`, `setup-pstack`, and `why`; their local files differ, so they are preserved as local variants rather than attributed to a specific upstream commit. As above, this subset comparison does not imply exact directory equality or establish original installation history.

## Other sources

The same local-file subset comparison matched `gh-accounts` against `joel611/skills` commit `88801be5a3a491c7be09d90e81122be95e4dca81`, `ask-matt` against `mattpocock/skills` commit `e4d08bbd9e963d9c2ffabefe892a6b2e7f3d1ed1`, `find-skills` against `vercel-labs/skills` commit `71e158fd4abf3aa2f1c9d51d06e83d74a1cfa862`, and `monorepo-management` against `wshobson/agents` commit `e66c24f24d475dff3d34cc3042038b4003ced44e`. These remain subset comparisons, not proof of installation history or exact directory equality.

`visual-evidence` and `mastra` did not match their respective current upstream snapshots. A later comparison against `joel611/skills` commit `20d6c5f22bf904d739ba0e0f7f90c6b227ac9f28` matched all four local files in each of `gh-accounts` and `visual-evidence`. No repository license was found, so the files themselves are not redistributed here. For personal reconstruction, review the public snapshot and any applicable terms, verify the individual file hashes below, and install only into absent target directories; `gh-accounts/scripts/switch.sh` requires its executable bit.

| Skill / relative file | SHA-256 |
| --- | --- |
| `gh-accounts/README.md` | `4d281ab2bb970d0a4b5aed3703412e4a04c3dc6eefad7e2192c9e4fe4054e362` |
| `gh-accounts/SKILL.md` | `ec73b911ce27022d0d4a9a89c57594521cce0509a5cd76cb1bfe3aa945e6a32a` |
| `gh-accounts/references/ssh-setup.md` | `d3b096c8df4293384264f4cc4d16d1f02581143966ba8c951356008f3d982f4a` |
| `gh-accounts/scripts/switch.sh` | `669c7534ec82473fa289cd2ed376bbf59611e21e3aefcf4e4022895848cbf503` |
| `visual-evidence/README.md` | `64a6f7da04ebb7f79e70944ff86e349011151a7012665795053699f4f36b8819` |
| `visual-evidence/SKILL.md` | `afed84ad7300904384b251a158339488410e7edc6fba17e7249d37562af69b48` |
| `visual-evidence/references/cursor-video.py` | `c1494e011a89fb1018f6aa158e99456d252cea02e76c5043abcfc113e89b0dcc` |
| `visual-evidence/references/github-attach.md` | `cdb56bc709721529d1f202e08edf9296a86d90a3ca7c14eaa3c7cb39e5535ee9` |

 Archives for `pbakaus/impeccable`, `stablyai/orca` and `vercel/turborepo` exceeded the 25 MB comparison limit. A later bounded per-file comparison against `stablyai/orca` commit `2ae9d27ed53a2a6ef4e106d97e6658f694136bbd` matched the local `orca-cli` and `orchestration` files; `turborepo` matched `vercel/turborepo` commit `66c6d8ab336a1d52e62cdb1140f8671daca6a578`. Against `pbakaus/impeccable` commit `63469aab280ac4e0829ef97f85f7a224c85569ca`, 36 files matched and 27 differed. Against `mastra-ai/skills` commit `5e29fa16633b884bdf52d2b7d8400c7a6e78caad`, 4 matched and 9 differed. No upstream code was installed or executed.
