---
skill: reflex:review
name: Reflex code and design review
perks: [validate]
---

# reflex:review — review our own code and design

Use this skill to hold our development review to the same source and evidence standard as an external review. It is a versioned procedure, not a model state or a second action controller. The human-readable review remains the judgment authority; the deterministic JSON is a program-consumption record. The **validated** perk checks that pair for bounded structural integrity in a confined run. A passed perk does not authenticate Git, prove the findings, approve a fix or authorize an action.

## Procedure

1. Name the exact repos, full source commits and timezone-bearing timestamps, changed paths and a separate dirty-worktree boundary. A named image tag does not pin dirty build inputs. Do not pass credentials, live addresses or private state to a reviewer.
2. Review executed code *and* design: inspect live caller/selector, exact source/commit, contracts, test result and negative controls. Independent reviewers challenge our own assumptions; reproduce consequential findings yourself. Classify introduced versus inherited, verified failure versus source-level possibility, severity and smallest correction. Report against our source, not against a generic checklist.
3. Write a human-readable Markdown report with an anchored findings table; owner disposition begins **pending**. Run the Reflex `tools/review/export.py` against trusted Git checkouts to produce deterministic `reflex/self-review-export/v0.1` JSON, then run its `--check` drift gate. This upstream step verifies Git blob anchors against local pinned commits; it is separate from this Cyberware perk and does not certify a remote owner.
4. Stage only the two review files together on the approved read-only cargo/workspace surface. Claim `reflex:review/validate` with the exact keys `REVIEW_MD_FILE` and `REVIEW_JSON_FILE`, pass their absolute same-directory paths during the governed step, and read back `review_validation.json` plus the Cyberware run ledger. The validator compares the Markdown bytes/digest, source name, priority rows, finding IDs, observations, proposed corrections, pending dispositions, subject pin formats and source-anchor formats. It does **not** fetch repositories or certify the claimed Git objects.
5. Present findings for explicit owner accept/reject/revise feedback. Keep any fix on its own approved scope; verify and compare the candidate against held-out cases before a separate promotion decision. Do not infer owner acceptance from successful validation. If the owner has not decided a finding (including IPv6 in the first case), leave it unresolved.

## Perk and boundaries

| perk | inputs | output | destructive |
|---|---|---|---|
| `validate` | `REVIEW_MD_FILE`, `REVIEW_JSON_FILE` (read-only files, same directory) | confined `review_validation.json` | no |

- Required output status is `valid_report_integrity_only` with `source_authenticated=false`, `findings_adjudicated=false`, `owner_disposition=pending`, `action_authorized=false`. Read the real output and the governed exod ledger; a catalog row is not an executed check.
- Refuse absent/oversized/symlinked files, changed Markdown, missing or duplicated rows, unanchored findings, non-pending dispositions and schema mismatch. Fail closed rather than marking a broken report clean.
- The SkillChip carries the mechanical validator and fixture, **not** a Salt shard. A future prepared Gemma review instinct may propose interpretations only, with versioned source consent and held-out evaluation; it never owns Cyberware credentials, corrections or promotion.
- Keep private review reports in their owning repository. The public SkillChip test fixture is explicitly synthetic and proves only the validator's format controls; it is not a real finding, source verification or approval. Each real report must be staged anew through the authorized workspace boundary.
