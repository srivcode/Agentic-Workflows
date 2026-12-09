---
name: vault-note
description: Save or find knowledge in the vault (the team's second brain): decisions, how-tos, glossary terms, research notes. Use when any role learns something worth keeping beyond this story, or needs to look something up before asking the human.
---
# Vault notes

The vault is an Obsidian-compatible folder of Markdown notes. Open `vault/` in Obsidian to browse the graph; nothing requires Obsidian.

## Where things go
| Folder | What |
|---|---|
| `profile/` | The human's style profile (git-ignored, personal) |
| `board/` | `sprint.md`, `backlog.md`, one file per story in `items/` |
| `specs/` | Functional specs with acceptance criteria |
| `decisions/` | ADRs |
| `design/` | UI/UX design notes per story, `tokens.md` design tokens |
| `knowledge/` | Evergreen notes: how-tos, gotchas, domain facts, glossary |
| `learnings/` | `inbox.md` (raw, anyone writes), `lessons.md` (curated, human-approved) |
| `proposals/` | Harness change proposals |
| `retros/`, `metrics/`, `logs/` | Loop history |

## Writing a note
- One idea per note, a clear title as the file name (`spring-profile-loading-order.md`).
- Front matter: `tags`, `created`, `source` (story id or URL).
- Link with `[[note-name]]`; add the note to `vault/index.md` under its section.
- Search before writing (Grep in `vault/`) and update an existing note instead of duplicating it.

## Finding
Grep `vault/` for the term, then follow `[[links]]`. Check `knowledge/` and `decisions/` before asking the human.
