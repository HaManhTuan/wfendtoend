# Research: Deeper interview in discover

- **Slug:** `deep-grill`
- **Date:** `2026-12-22`
- **Mode:** discover
- **Question:** What must change in `grilling` / `discover` / gate so the interview stops being shallow?

Mode kept: discover (Q&A log). Cited / evidence sections deleted.

## Sources

| Source | Date seen | Taken | Fact or inference |
|--------|-----------|-------|-------------------|
| `hooks/wf_hook.py:113-122` (`qa_answered`) | 2026-12-22 | One non-placeholder `**A:**` line opens the gate | fact |
| `skills/grilling/SKILL.md` | 2026-12-22 | Algorithm: ask highest-leverage question, update tree, repeat. No follow-up rule for vague answers; options written by the agent, Recommended first | fact |
| `skills/discover/SKILL.md` § Interview coverage | 2026-12-22 | 10 coverage areas listed as advice; nothing records which were covered | fact |
| `artifacts/research/*.md` | 2026-12-22 | Q counts: claude-native 4, delivery-gates 0, pro-templates 8; example team-invites 7 | fact |
| `agents/requirements-reviewer.md` | 2026-12-22 | Reviews SPEC vs Q&A after SPEC is written; does not look for questions never asked | fact |
| chat (tuanhm) | 2026-12-22 | “Phần phỏng vấn vẫn chưa triệt để, vẫn nông lắm” | fact |

## Profile

`standard` (Q20): one kit feature touching hook, lint, three skills, the research template and one new agent; no new sensitive surface.

## Known from context

- Gate opens on one non-placeholder `**A:**` line — `hooks/wf_hook.py:113-122`.
- `accept finding:` only matches `R\d+` — `hooks/wf_hook.py:33`; accepted blockers are checked against `artifacts/reviews/<slug>-spec-review.md` — `hooks/wf_hook.py:178-229`.
- Lint kinds are spec / design / plan / tickets; research is not linted — `scripts/spec_lint.py:713-745`.
- v1/v2 switch for SPECs is the `**Template:** v2` header — `scripts/spec_lint.py:163`; the same pattern fits `**Interview:** v2`.
- Grilling has no drill-down or option-bias rule — `skills/grilling/SKILL.md`; coverage list is advice only — `skills/discover/SKILL.md` § Interview coverage.
- No real `*-spec-review.md` exists in this repo, so the success metric has no baseline.

## Spec snapshot

- Research v2 (`**Interview:** v2`, `**Profile:**`, `## Known from context`, `**Area:**` on every Q).
- Coverage = areas with ≥ 1 answered Q. lite needs problem, flows, rules, edge, scope, constraints; standard/full need all 10; standard/full also need a pre-mortem Q.
- n.a. / defer is a user answer tagged with the area; one multiSelect may close several areas.
- Drill-down: a follow-up names the missing criterion (actor / number / failure behavior); stop when met, on "đủ", or after 3 levels.
- Open free-text questions only for problem and pre-mortem, at most 2 per task, with an example. "(Recommended)" only with a technical basis.
- Progress line every turn; closing summary table before the SPEC.
- standard/full: interview-reviewer writes `<slug>-interview-review.md` (gaps I1…); open gaps block via lint + gate; `accept finding: I<n>` closes one.
- Applies to discover and grill-me (grill-me: drill-down, open-question, Recommended and context rules; no coverage gate). `/wf:bug` unchanged. Old research keeps the old rule.

## Confirmed

- All four shallowness symptoms are real for the user (Q1); requirements the user had to rewrite span rules, error flows/edge cases, goals/scope, roles/screens (Q15).
- Mechanisms wanted: drill-down loop, context scan before asking, independent interview reviewer + pre-mortem (Q2).
- Gate blocks on coverage, not on a question count (Q3).
- Scope: `discover` (`/wf:feature`, `/wf:greenfield`) and `grill-me`; `/wf:bug` unchanged (Q4).
- Success: first-round `requirements-reviewer` has ≤ 2 findings of severity major or blocker (Q16).

## Assumptions

- none

## Ambiguities

| Item | Status | Resolution |
|------|--------|------------|
| Q2 did not select "coverage table", Q3 selected "gate by coverage" — the gate needs some record of coverage | closed | Q5: `**Area:**` tag per question |
| How to fix "options are restrictive" (Q1) | closed | Q6 |
| Who may mark an area deferred / n.a. | closed | Q7: the user, as an answer in the log |
| When the drill-down loop stops | closed | Q8 |
| Required areas per profile | closed | Q9 |
| Interview reviewer + pre-mortem: when, and does it gate | closed | Q10, Q11 |
| Context scan: recorded where, required when | closed | Q12 |
| Pre-mortem causes (fatigue, small tasks, pointless follow-ups, typing cost) | closed | Q19 mitigations |
| screens area | closed | Q24 |

## Q&A log

### Q1. Khi grill bằng wf, bạn thấy nó nông theo kiểu nào?

**A:** Cả bốn: hỏi ít rồi dừng sớm; không hỏi đào sâu khi trả lời mơ hồ; câu hỏi chung chung, không dựa trên code/context; lựa chọn gò bó (hay bấm "(Recommended)" cho nhanh).

### Q2. Nên thêm những cơ chế nào để grill sâu hơn?

**A:** Vòng đào sâu (câu trả lời mơ hồ thì bắt buộc hỏi tiếp: ví dụ thật, phản ví dụ, con số biên, khi lỗi thì sao); quét context trước khi hỏi (chỉ hỏi phần code không trả lời được); reviewer độc lập + pre-mortem trước khi viết SPEC. Không chọn "bảng coverage + gate".

### Q3. Gate code nên chặt tới mức nào với độ sâu phỏng vấn?

**A:** Chặn theo coverage: gate chỉ mở khi mọi vùng bắt buộc của profile đã covered, hoặc user tự gõ defer / n.a. Không đếm số câu.

### Q4. Phạm vi áp dụng?

**A:** feature + greenfield (discover) và grill-me. `/wf:bug` giữ luồng diagnose như cũ.

### Q5. Gate chặn theo coverage cần biết vùng nào đã hỏi — ghi coverage thế nào?

**A:** Tag Q-id theo vùng: mỗi câu trong Q&A log có dòng `**Area:** <vùng>`. Gate và lint tự suy ra vùng đã covered. Không có bảng riêng để agent tự đánh dấu.

### Q6. Làm sao bớt "lựa chọn gò bó"?

**A:** Hai cách: (1) câu mở, text tự do, không đáp án sẵn cho vùng gốc (vấn đề, ai bị chặn, ví dụ lần gần nhất gặp chuyện này); (2) chỉ đánh "(Recommended)" khi có căn cứ kỹ thuật (code, chuẩn); câu về nghiệp vụ hay mong muốn của user thì không gợi ý. Không chọn: hỏi lại khi bấm Recommended; đáp án kèm hệ quả.

### Q7. Một vùng được đánh defer / n.a. bằng cách nào?

**A:** Bằng câu trả lời của user: agent phải hỏi "vùng X có áp dụng không?", user trả lời n.a. / defer; câu đó nằm trong Q&A log với Area tương ứng. Không cần gõ lệnh.

### Q8. Vòng đào sâu dừng khi nào?

**A:** Khi câu trả lời đủ tiêu chí cụ thể: có người làm cụ thể, con số hoặc ngưỡng (nếu có), hành vi khi lỗi; hoặc khi user nói "đủ". Tối đa 3 tầng hỏi tiếp cho mỗi nhánh.

### Q9. Mỗi profile bắt buộc những vùng nào?

**A:** lite: 6 vùng (problem, flows, rules, edge, scope, constraints). standard và full: cả 10 vùng (problem, roles, flows, rules, data, screens, edge, nfr, scope, constraints); mỗi vùng covered hoặc user trả lời n.a. / defer.

### Q10. Reviewer phỏng vấn độc lập chạy khi nào, có chặn không?

**A:** standard/full, chặn SPEC. Chạy một lần khi agent thấy đủ coverage, trước khi viết SPEC; ghi vào `artifacts/reviews/<slug>-interview-review.md`. Gap còn mở thì phải hỏi tiếp hoặc user gõ accept. lite bỏ qua.

### Q11. Pre-mortem làm thế nào?

**A:** User trả lời một câu mở ở cuối vòng phỏng vấn; mỗi nguyên nhân user nêu thành một nhánh hỏi tiếp. Bắt buộc với standard/full.

### Q12. Quét context trước khi hỏi được ghi và kiểm thế nào?

**A:** Mục bắt buộc `## Known from context` trong research (sự thật kèm `path:line`, hoặc `greenfield: no code yet`); lint báo lỗi nếu trống. Agent không hỏi điều đã có trong mục này, trừ để xác nhận.

### Q13. (problem, câu mở) Lần gần nhất grill nông gây hậu quả gì?

**A:** "Tôi tự viết lại yêu cầu." — chưa nêu task và phần nào phải viết lại → hỏi tiếp (tầng 1).

### Q14. (problem, câu mở) Dấu hiệu nào cho biết phỏng vấn đã đủ sâu?

**A:** Số finding `requirements-reviewer` bắt được giảm. — chưa có con số → hỏi tiếp (tầng 1).

### Q15. (problem, drill Q13) Khi tự viết lại yêu cầu, thường phải viết lại phần nào?

**A:** Cả bốn: nghiệp vụ / quy tắc; luồng lỗi / edge case; mục tiêu / phạm vi; quyền / màn hình.

### Q16. (problem, drill Q14) Ngưỡng "phỏng vấn đủ sâu" là gì? (chưa có số liệu nền: repo chưa có `*-spec-review.md` thật)

**A:** Vòng review đầu của `requirements-reviewer` có ≤ 2 finding mức major hoặc blocker.

### Q17. (pre-mortem) 3 tháng sau user tắt / né phỏng vấn sâu — vì sao?

**A:** Cả bốn: hỏi quá nhiều nên mệt; task nhỏ vẫn bị hỏi nặng; câu hỏi tiếp vô nghĩa; câu mở tốn công gõ. (Hỏi bằng lựa chọn + Other thay vì câu mở: user đã bỏ qua câu mở lần trước.)

### Q18. (constraints) Luật mới áp cho task nào ở repo đang dùng wf?

**A:** Chỉ research mới có dòng `**Interview:** v2`. Task đang làm dở giữ luật cũ.

### Q19. (pre-mortem, drill Q17) Cách giảm rủi ro nào đưa vào SPEC?

**A:** Cả bốn: (1) task nhỏ: một câu multiSelect "vùng nào KHÔNG áp dụng?" đóng nhiều vùng cùng lúc; (2) mỗi lượt ghi dòng tiến độ "coverage 6/10 — còn: …"; (3) câu hỏi tiếp phải nêu tiêu chí còn thiếu (người làm / con số / hành vi khi lỗi), đủ tiêu chí thì cấm hỏi tiếp, user gõ "đủ" là dừng nhánh; (4) câu mở chỉ cho problem và pre-mortem, tối đa 2 câu mở mỗi task, kèm ví dụ mẫu; trả lời ngắn cũng được, agent đào tiếp bằng lựa chọn dựng từ câu trả lời.

### Q20. (scope) Profile cho thay đổi này?

**A:** standard.

### Q21. (nfr, screens) Vùng nào không áp dụng?

**A:** nfr: n.a. (không thêm NFR mới ngoài fail-open và timeout hook đã có). screens: không đánh n.a. → hỏi tiếp ở Q24.

### Q22. (edge) Agent tự gắn `**Area:**` sai hoặc tự viết câu trả lời n.a. thay user để mở gate?

**A:** Reviewer bắt: interview-reviewer kiểm mỗi Area khớp nội dung câu và n.a. là lựa chọn thật của user. lite không có reviewer nên chấp nhận rủi ro (giống hạn chế hiện tại của `**A:**`).

### Q23. (roles) Gap do interview-reviewer tìm ra mà user muốn bỏ qua thì đóng thế nào?

**A:** `accept finding: I<n> <lý do>` — dùng lại lệnh accept sẵn có (hook ghi log), id gap dạng I1, I2… để không trùng R của spec-review.

### Q24. (screens, drill Q21) User nhìn thấy tiến độ và kết quả phỏng vấn ở đâu?

**A:** Dòng tiến độ trong chat mỗi lượt, và bảng tóm tắt khi đóng phỏng vấn (vùng → quyết định chốt → Q-id) để user sửa trước khi agent viết SPEC. Không chọn: `/wf:status`, SessionStart.

### Q25. (constraints) Task này cần interview-reviewer nhưng agent chưa tồn tại — xử lý vòng này?

**A:** Ghi miễn trong research: interview review n.a. vì agent chưa có; `requirements-reviewer` vẫn chạy trên SPEC. Research này không mang `**Interview:** v2` nên gate cũ áp dụng.

### Q26. (scope, from spec review R5) Vùng defer phải thể hiện gì trong SPEC?

**A:** Một dòng Open questions với Blocks = yes: SPEC không duyệt được tới khi trả lời. n.a. thì không cần gì.

### Q27. (flows, from spec review R8) Gap của interview review được coi là đóng khi nào?

**A:** Khi trỏ tới một Q-id có thật, đánh số sau Q cuối lúc review chạy; lint kiểm. Không chạy lại reviewer.

### Q28. (roles, from spec review R4) Ai chọn profile?

**A:** Agent đề xuất và ghi lý do, không cần hỏi user; lint kiểm profile của research và SPEC khớp nhau.

### Q29. (flows, from spec review R9) Thứ tự bảng tóm tắt và interview review (standard/full)?

**A:** Review trước, tóm tắt sau: đủ coverage → reviewer → hỏi các gap → bảng tóm tắt một lần.

### Q30. (rules, from spec review R17) Task /wf:feature né gate coverage bằng `**Mode:** grill-me` / `cited`?

**A:** Có SPEC thì phải discover: nếu `artifacts/specs/<slug>.md` tồn tại, research v2 phải có Mode discover, không thì lint báo lỗi.

### Q31. (edge, from spec review R24) Agent có thể bỏ sót gap khi chép từ reviewer?

**A:** Lưu nguyên output reviewer: file review có mục `## Reviewer output` chép nguyên văn; lint kiểm mọi `I<n>` trong đó đều có dòng trong bảng gap.

### Q32. (rules, from design review R26) Agent bỏ dòng `**Interview:** v2` để quay về gate cũ?

**User:** SPEC mới đánh dấu (Recommended)

**A:** Template SPEC thêm dòng `**Interview:** v2`; SPEC có dòng này thì research phải là v2, không thì lint báo lỗi. SPEC cũ (2.0.x) không có dòng này nên task đang dở không bị khóa. Thêm amendment A1 vào SPEC.

### Q33. (scope, from spec review R37) Research làm trước khi nâng cấp, SPEC viết sau (template mới có `**Interview:** v2`)?

**User:** Khóa, phỏng vấn bổ sung

**A:** Lint báo lỗi; agent chuyển research sang v2 (gắn Area cho câu cũ, hỏi thêm vùng còn thiếu). Với trường hợp này, Q33 thay Q18.

### Q34. (edge, from spec review R38) Agent bỏ dòng `**Interview:** v2` ở cả research lẫn SPEC?

**User:** Hiện rõ khi xin duyệt

**A:** Khi xin duyệt SPEC, agent ghi `Interview: v2` hoặc `Interview: cũ — gate cũ` trong tin nhắn xin duyệt và bảng tóm tắt; requirements-reviewer báo finding minor khi SPEC thiếu dòng này.

### Q35. (screens, from spec review R63) Dòng tiến độ standard/full có tính pre-mortem vào mẫu số không?

**User:** Giữ /10, liệt kê premortem

**A:** Mẫu số chỉ đếm 10 vùng; pre-mortem và gap chỉ liệt kê sau `còn:` (ví dụ `coverage 6/10 — còn: data, edge, nfr, screens, premortem`, rồi `10/10 — còn: I2`). Đưa vào amendment A2.

## Decisions

| Decision | Alternatives rejected | Why |
|----------|----------------------|-----|
| Gate on coverage, no question floor | coverage + minimum count; warn only | Q3 |
| Bug flow out of scope | include `/wf:bug` | Q4 |
| Coverage derived from `**Area:**` tags in the Q&A log | separate coverage table; reviewer verdict only | Q5 — the agent cannot tick a box without a question behind it |
| n.a. / defer is a user answer in the log, no typed command | `skip area:` command; agent-written n.a. | Q7 — fewer commands; reviewer checks it (Q22) |
| Drill-down stop: actor + number/threshold + failure behavior, or "đủ", max 3 levels | unlimited; one level | Q8 |
| Interview review blocks SPEC for standard/full; gaps closed by a new answer or `accept finding: I<n>` | advisory only; all profiles | Q10, Q23 |
| New rules only for research with `**Interview:** v2` | apply to every task at once | Q18 — in-flight tasks are not locked mid-way |
| Profile `standard` | full, lite | Q20 — one kit feature, no new sensitive surface |

## Interview review

n.a. for this task — the interview-reviewer agent does not exist yet (Q25). This research is not `**Interview:** v2`; the old gate applies. `requirements-reviewer` still reviews the SPEC.
