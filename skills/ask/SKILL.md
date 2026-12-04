---
name: ask
description: >-
  Router — recommend the one `/wf:` slash and skill chain that fits the situation.
  Use when the user is unsure how to start, or says "what should I run".
disable-model-invocation: true
---

# /wf:ask

Recommend **one** next slash and its artifact paths. Do not start implementing.

## Steps

1. If the user did not say, ask what they want (feature, bug, research, refactor, epic, teach, ship, harness) — one AskUserQuestion.
2. Map it with the table below.
3. Name the slash first, then the skill chain and the artifact paths it writes.
4. Remind them: grilling comes before code unless they type `skip grill: …`, and every phase appends to the run log.
5. Stop. Wait for them to type the slash, or to tell you to run that flow now.

## Map

| User intent | Suggest |
|-------------|---------|
| Vague product idea | `/wf:greenfield` |
| New feature, behavior change | `/wf:feature` |
| Already grilled in chat | `/wf:feature`, which uses `to-spec` instead of a new interview |
| Plan or tickets exist, build | `/wf:status` to resume, then `implement` |
| Flaky login, regression | `/wf:bug` |
| Where are we? | `/wf:status` |
| Three approaches race | `parallel-worktrees` (inside `/wf:feature` implement) |
| Epic, many unknowns | `/wf:wayfinder` |
| UI direction unclear | `/wf:prototype` |
| Inbox grooming | `/wf:triage` |
| Jargon mess | ask me to apply `domain-modeling` |
| Copy how an app works (authorized) | `evidence-research` → then `/wf:feature` |
| Library / RFC question | ask me to `research` it |
| Codebase feels tangled | `/wf:architecture` |
| Confused by the last message | `wait-what` |
| End of day, switching agent | `/wf:handoff` |
| Commit or open a PR | `ship` (after verify) |
| Deploy, publish, or hand a build to users | `/wf:release` |
| Writing a new skill or hook text | `writing-for-agents` |
| Repo still has the Cursor version of this kit | `/wf:migrate` |
