# wf — quy trình A→Z cho Claude Code (wfendtoend)

Plugin Claude Code đưa agent đi hết vòng: ý tưởng → phỏng vấn (grill) → SPEC → plan → ticket → code (TDD) → review → verify → commit → release.

Khác với một bộ prompt: các luật cứng được **hook chặn thật**. Agent không sửa được code khi SPEC chưa được duyệt, và không thể nói "xong" khi chưa verify.

Repo: [HaManhTuan/wfendtoend](https://github.com/HaManhTuan/wfendtoend)

---

## Tóm tắt

1. **Cài plugin** một lần trên máy.
2. Trong repo app: **`/wf:setup`** (một lần / repo — bật gate).
3. Gõ **`/wf:feature`** (tính năng) · **`/wf:greenfield`** (app mới) · **`/wf:bug`** (lỗi).
4. **Trả lời grill** (agent hỏi bằng hộp chọn, tối đa 4 câu/lượt; mỗi lượt kết thúc bằng dòng `coverage 6/10 — còn: …`). Agent hỏi tiếp tới khi mỗi câu trả lời có người làm, con số và cách xử lý khi lỗi; gõ "đủ" để dừng một nhánh.
5. Đọc SPEC trong `artifacts/specs/` → **duyệt**. Trước khi hỏi duyệt, agent chạy **lint** và (profile standard/full) **reviewer độc lập**. Trước bước này hook **chặn** mọi lần sửa code.
6. standard/full: duyệt **DESIGN** (`artifacts/designs/`). Duyệt plan/tickets → agent implement → `dual-review` → `verify` (có bảng acceptance).
7. Bảo **commit** khi hài lòng (`ship`) — đó là git, chưa phải người dùng có bản.
8. Muốn đưa bản cho người dùng: **`/wf:release`** (changelog, migrate, rollback, người ký).
9. Phiên sau: mở Claude là thấy ngay task đang làm; hoặc gõ **`/wf:status`**.

---

## Cài đặt

Yêu cầu: Claude Code, `git`, Python 3 (`python3`, hoặc `python` trên Windows/Git Bash; hook dùng thư viện chuẩn). Thiếu Python thì hook lỗi im lặng và **không có gate nào chạy** — `/wf:setup` kiểm tra điều này.

Trong Claude Code:

```text
/plugin marketplace add HaManhTuan/wfendtoend
/plugin install wf@wfendtoend
```

Hoặc từ shell, cài theo project (ghi vào `.claude/settings.json`, commit được cho cả team):

```bash
claude plugin marketplace add HaManhTuan/wfendtoend
claude plugin install wf@wfendtoend --scope project
```

Cập nhật: `/plugin` → Installed → **Update now** (hoặc `claude plugin update wf@wfendtoend` từ shell), rồi `/reload-plugins` để phiên đang mở nhận bản mới. Marketplace bên thứ ba mặc định **không** tự update; bật trong `/plugin` → Marketplaces nếu muốn.

### Cho cả team

`/wf:setup` có thể thêm vào `.claude/settings.json` của repo:

```json
{
  "extraKnownMarketplaces": {
    "wfendtoend": { "source": { "source": "github", "repo": "HaManhTuan/wfendtoend" } }
  },
  "enabledPlugins": { "wf@wfendtoend": true }
}
```

Mỗi người vẫn phải tin cậy folder (trust) và cài một lần.

### Repo đang dùng bản Cursor cũ

```text
/wf:migrate
```

Hoặc chạy script trực tiếp (luôn dry-run trước):

```bash
/path/to/wfendtoend/scripts/migrate-from-cursor.sh /path/to/app --dry-run
/path/to/wfendtoend/scripts/migrate-from-cursor.sh /path/to/app
```

Script chỉ xoá file có nội dung **trùng đúng** một phiên bản kit đã phát hành (so hash với `scripts/legacy-kit-hashes.txt`). File bạn đã sửa và file không phải của kit được giữ lại và liệt kê. Mọi thứ bị xoá đều có backup trong `.wfendtoend-backup/<thời gian>/`. `GLOSSARY.md`, `docs/agents/issue-tracker.md`, `artifacts/` không bị đụng tới.

---

## Ví dụ: website bán hàng

```bash
mkdir -p ~/code/my-shop && cd ~/code/my-shop && git init -b main
claude
```

```text
/wf:setup
/wf:greenfield Làm website bán hàng MVP: catalog, giỏ hàng, checkout giả lập. Chưa cần thanh toán thật.
```

| # | Agent làm | Skill | File để xem |
|---|-----------|-------|-------------|
| 1 | Đặt task hiện tại, ghi run-log | `run-log` | `artifacts/.wf/current`, `artifacts/reviews/shop-mvp-run-log.md` |
| 2 | Phỏng vấn tới đủ coverage (hộp chọn, ≤4 câu/lượt) → interview reviewer (standard/full) → bảng tóm tắt bạn xác nhận | `discover` → `grilling`, agent `interview-reviewer` | `artifacts/research/shop-mvp.md`, `artifacts/reviews/shop-mvp-interview-review.md` |
| 3 | Viết SPEC (profile `full`) → lint → reviewer → **bạn duyệt** | `discover`, `artifact-review` | `artifacts/specs/shop-mvp.md`, `artifacts/reviews/shop-mvp-spec-review.md` |
| 4 | Khoá scope (trong SPEC) | `lock-scope` | SPEC |
| 4b | Thiết kế kỹ thuật → **bạn duyệt** | `write-design` + `artifact-review` | `artifacts/designs/shop-mvp.md` |
| 5 | Plan + rủi ro | `write-plan`, `risk-assess` | `artifacts/plans/shop-mvp.md` |
| 6 | Cắt ticket | `to-tickets` | `artifacts/tickets/shop-mvp.md` |
| 7 | Bạn nói "làm đi" | `implement` + `tdd` | code |
| 8 | Review 2 trục song song | `dual-review` (2 sub-agent) | `artifacts/reviews/shop-mvp.md` |
| 9 | Chạy check, bảng acceptance | `verify` | `artifacts/reviews/shop-mvp-verify.md` |
| 10 | Bạn nói "commit" | `ship` | git |

Bỏ phỏng vấn (không khuyến nghị) — phải chính bạn gõ:

```text
skip grill: MVP chỉ catalog + cart localStorage, không auth
```

Hook ghi lại câu này; agent tự viết waiver vào file thì **không** được tính.

---

## Gate (hook)

Hook chỉ chạy trong repo có thư mục `artifacts/` (do `/wf:setup` tạo). Repo khác không bị ảnh hưởng.

| Hook | Khi nào | Làm gì |
|------|---------|--------|
| **SessionStart** | mở phiên, resume, `/clear`, sau compact | Nạp router (slash, pipeline, luật) + bảng phase của task hiện tại |
| **Edit gate** (PreToolUse: Edit/Write/MultiEdit/NotebookEdit) | agent sửa file ngoài `artifacts/`, `docs/adr/`, `GLOSSARY.md` | Chỉ cho qua khi: Q&A đã trả lời (hoặc waiver bạn gõ; research `- **Interview:** v2` thì phải qua `spec_lint.py <slug> --only research`: đủ area, có pre-mortem, interview review không còn gap mở) **và** SPEC `**Status:** approved` (SPEC v2: lint sạch; standard/full: thêm DESIGN đã duyệt + lint sạch, và spec review còn khớp hash, không blocker mở); hoặc bug note có `## Root cause`; hoặc bạn gõ `skip gate: …` trong phiên này |
| **Waiver** (UserPromptSubmit) | bạn gõ `skip grill: …` / `skip gate: …` / `accept finding: R<n> …` / `accept finding: I<n> …` | Ghi vào `artifacts/.wf/waivers.log`. Agent không được sửa file này |
| **Done gate** (Stop) | agent nói "xong / done / fixed…" mà code mới hơn file verify | Bắt agent quay lại `verify` (một lần, không lặp) |

Lối thoát cho sửa vặt (typo): gõ `skip gate: sửa typo footer`.

Giới hạn đã biết: hook không chặn ghi file qua shell (`echo > file` trong Bash). Router dặn agent không lách, nhưng đó không phải chặn cứng. Hook lỗi nội bộ → **cho qua** và in cảnh báo (không bao giờ khoá phiên).

---

## Cheat sheet — slash

| Gõ | Khi nào |
|----|---------|
| `/wf:feature` | Tính năng mới / đổi hành vi |
| `/wf:greenfield` | Sản phẩm mới |
| `/wf:bug` | Bug / regression |
| `/wf:review-spec` | Review lại SPEC / DESIGN / PLAN (khi gate báo review thiếu hoặc cũ) |
| `/wf:status` | Đang ở đâu? `/wf:status <slug>` chuyển task, `/wf:status done` đóng task |
| `/wf:ask` | Không biết bắt đầu từ đâu |
| `/wf:setup` | Lần đầu trong repo |
| `/wf:migrate` | Repo còn bản Cursor cũ |
| `/wf:wayfinder` | Epic / nhiều quyết định chưa rõ |
| `/wf:prototype` | Thử thiết kế, vứt đi được |
| `/wf:architecture` | Khảo sát chỗ cần làm sâu module |
| `/wf:triage` | Xử lý inbox issue |
| `/wf:handoff` | Hết context / đổi người |
| `/wf:release` | Đưa bản đã verify tới người dùng |
| `/wf:retro` | Cải tiến harness sau phiên |
| `/wf:teach` | Học, không ship |

Các skill phase (`discover`, `write-plan`, `implement`, `ship`…) và primitive (`tdd`, `verify`, `run-log`…) do agent tự nạp khi tới bước — bạn không cần gõ.

## Phỏng vấn v2 (research `- **Interview:** v2`)

| Profile | Area bắt buộc | Thêm |
|---------|---------------|------|
| `lite` | problem, flows, rules, edge, scope, constraints (6) | — |
| `standard` / `full` | 10 area: thêm roles, data, screens, nfr | pre-mortem + interview review |

- Trước câu hỏi đầu, agent đọc code, artifacts, `GLOSSARY.md` và ghi vào `## Known from context` (kèm `path:line`). Điều đã ghi ở đó thì agent chỉ hỏi để xác nhận.
- Chỉ 2 câu hỏi mở (vấn đề và pre-mortem), có câu trả lời mẫu. Còn lại là hộp chọn; "(Recommended)" chỉ khi có căn cứ kỹ thuật (code, chuẩn, số đo), không bao giờ cho câu hỏi nghiệp vụ.
- Area không áp dụng: bạn chọn trong câu "area nào KHÔNG áp dụng?" (`n.a.`). Area muốn quyết sau: `defer`; SPEC sẽ có dòng Open questions `(area: <key>) | yes`, nên chưa duyệt được tới khi trả lời.
- Lint (`spec_lint.py <slug> --only research`) chặn khi thiếu area, thiếu pre-mortem, interview review thiếu hoặc còn gap mở. `skip grill: …` do bạn gõ thì bỏ qua các luật này.
- `grill-me` (quyết định không phải code) dùng cùng cách hỏi nhưng không có gate coverage (`- **Mode:** grill-me`).
- Research cũ (không có dòng `Interview: v2`) vẫn theo gate cũ. SPEC mới có `- **Interview:** v2` thì research cũng phải là v2.

## SPEC, DESIGN, PLAN chuẩn (template v2)

Template theo chuẩn: SPEC theo ISO/IEC/IEEE 29148, DESIGN là design doc / arc42 với sơ đồ C4 và sequence (Mermaid), ADR theo MADR. Ví dụ mẫu: `templates/examples/` (profile standard nên không có các mục chỉ dành cho full) (tính năng mời thành viên, profile standard).

| Profile | Khi nào | Cần gì trước khi code |
|---------|---------|------------------------|
| `lite` | 1 route / 1 rule / 1 hành vi, không entity mới, không màn hình mới | SPEC 8 mục bắt buộc, lint sạch |
| `standard` | một tính năng (mặc định) | SPEC + DESIGN được duyệt, lint sạch, review không còn blocker |
| `full` | sản phẩm, epic, hoặc có sensitive surface | như standard + STRIDE, state model, notification, release |

SPEC v2 có: use case (luồng chính, luồng phụ, luồng lỗi), FR có priority (MoSCoW), nguồn (Q-id) và use case, acceptance criteria Given/When/Then (Must cần ≥ 2 AC, có 1 AC âm), business rule, ma trận phân quyền, data dictionary + ERD, state model, màn hình kèm trạng thái, NFR đo được, edge case. Heading và id bằng tiếng Anh (lint đọc); nội dung viết bằng ngôn ngữ của bạn.

**Lint** — `scripts/spec_lint.py` trong plugin; agent tự chạy trước mỗi lần hỏi duyệt (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_lint.py" <slug>`), gate cũng gọi nó. Lint kiểm tra cấu trúc và truy vết: mục bắt buộc đã điền, không còn `<placeholder>`, id không trùng và tham chiếu đúng, FR nào cũng có AC, DESIGN có test cho mọi FR, PLAN truy vết đủ FR/NFR/BR → step → ticket → test, ticket nào cũng có test case. Lint không đánh giá nội dung có hợp lý không; phần đó do reviewer làm.

**Reviewer độc lập** (standard/full, chạy song song trước mỗi lần hỏi duyệt, hoặc khi gõ `/wf:review-spec`):

| Agent | Góc nhìn | Rubric | Skill |
|-------|----------|--------|-------|
| `interview-reviewer` | BA không dự phỏng vấn: Q&A đã đủ sâu chưa, area gắn đúng chưa, n.a. có phải bạn chọn không (chạy một lần, trước bảng tóm tắt) | `IV-*` (BABOK elicitation) | — |
| `requirements-reviewer` | BA/requirements engineer không dự phỏng vấn: so SPEC với Q&A | `RQ-*` (ISO 29148) | `domain-modeling` |
| `design-reviewer` | kiến trúc sư trực on-call: DESIGN có đáp ứng SPEC, an toàn, hợp codebase | `DS-*` (arc42, ISO 25010, OWASP ASVS, STRIDE) | `codebase-design` |
| `plan-reviewer` | tech lead giao hàng: thứ tự, truy vết tới test, kích thước | `PL-*` (traceability, INVEST, TDD) | `risk-assess`, `tdd` |

Rubric nằm trong `skills/review-spec/rubrics/`. Mỗi finding ghi id luật, bằng chứng (Q-id hoặc số dòng) và mức độ blocker / major / minor. Câu hỏi chỉ bạn trả lời được thì agent hỏi lại bạn, không tự đoán. Muốn giữ nguyên một blocker thì chính bạn gõ `accept finding: R3 <lý do>`; với gap của interview review thì gõ `accept finding: I2 <lý do>`. Agent tự ghi `accepted` thì không được tính.

Artifact cũ (không có dòng `Template: v2`) vẫn dùng luật gate cũ.

## File trong repo app sau setup

| Path | Vai trò |
|------|---------|
| `artifacts/**/*.md` | Audit trail — **commit** |
| `artifacts/.wf/` | Trạng thái local (task hiện tại, waiver) — không commit |
| `GLOSSARY.md` | Ngôn ngữ chung |
| `docs/adr/` | Quyết định kiến trúc |
| `docs/agents/issue-tracker.md` | Tracker + label |

Template SPEC/PLAN/… nằm trong plugin, không copy vào repo app.

## Nguyên tắc cứng

1. Không code trước discover + SPEC được duyệt, lint sạch (và DESIGN + review với standard/full) — hook chặn.
2. Không giả định ngầm: research có **Q&A log** (v2: đủ area theo profile, câu trả lời của bạn nằm nguyên văn ở `**User:**`) hoặc **Waiver**.
3. Không nói "xong" khi chưa có verify (exit code + bảng acceptance).
4. Ship là git. Release là người dùng.
5. Một slice dọc một lần; tidy chỉ khi xanh.
6. Song song chỉ trong git worktree riêng; merge xong verify lại.

---

## Kết hợp skill ngoài (tuỳ chọn, không nằm trong core)

- **Frontend:** `npx skills add anthropics/skills --skill frontend-design`; smoke trình duyệt bằng `agent-browser` nếu có (verify ghi "browser smoke skipped" nếu không).
- **[Ponytail](https://github.com/DietrichGebert/ponytail):** phong cách code "lazy senior" khi implement/review. Cài theo hướng dẫn Claude Code trong repo của nó. Không chép `CLAUDE.md`/`AGENTS.md` của Ponytail đè lên cấu hình project.
- **[security-audit](https://github.com/cloudflare/security-audit-skill):** săn lỗ hổng nhiều pha trước release khi SPEC có sensitive surface (auth, PII, payment, upload, multi-tenant, public API):

  ```bash
  npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit
  ```

  Finding `confirmed` → `/wf:bug` → verify → ship. Ghi path report vào verify/release (mục Sensitive surface).

---

## Phát triển kit này

```bash
claude --plugin-dir .          # chạy Claude với plugin từ working tree
bash scripts/check-kit.sh      # validate plugin, frontmatter, chuỗi gọi skill, test hook + migrate
```

| Path | Vai trò |
|------|---------|
| `.claude-plugin/` | `plugin.json` (plugin `wf`) + `marketplace.json` (`wfendtoend`) |
| `skills/` | 46 skill: entry (`/wf:…`), phase, primitive |
| `agents/` | `standards-reviewer`, `spec-reviewer` cho `dual-review`; `requirements-reviewer`, `design-reviewer`, `plan-reviewer` cho `artifact-review`; `interview-reviewer` cho `discover` |
| `hooks/` | `hooks.json`, `wf_hook.py`, `router.md` (≤ 6000 ký tự) |
| `templates/` | SPEC, DESIGN, PLAN, TICKETS, ADR, SPEC-REVIEW (v2), RESEARCH và INTERVIEW-REVIEW (interview v2), VERIFY, BUG, …; `examples/` là ví dụ mẫu |
| `scripts/` | `spec_lint.py`, `check-kit.sh`, `setup-project.sh`, `migrate-from-cursor.sh`, `gen-legacy-hashes.sh`, `new-worktree.sh` |
| `tests/` | test hook, test lint (Python unittest), test setup, test migrate |

Quy tắc phân loại skill (check-kit kiểm tra):

- **Entry** — `disable-model-invocation: true`; người dùng gõ `/wf:<name>`.
- **Phase** — agent nạp `wf:<name>` khi tới bước; không được tắt model-invocation, nếu không chuỗi `/wf:feature` gãy.
- **Primitive** — `user-invocable: false`; ẩn khỏi menu `/`.

Phát hành phiên bản mới: chạy `/wf:release` — nó tăng `version` trong `.claude-plugin/plugin.json` (người dùng đứng ở version cũ cho tới khi bạn tăng).

## License

MIT — xem `ATTRIBUTION.md`.
