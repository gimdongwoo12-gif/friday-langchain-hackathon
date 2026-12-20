# 핵심 실행 기록 (8건)

> ⚠️ 오프라인 재현: 스크립트 모델이 도구 호출 순서를 미리 정해 두고, Deep Agents 하네스(계획·서브에이전트·승인 게이트·정책 검증·상태 파일)는 실제로 실행된 결과다. 실제 LLM 판단 기록이 아니다.

## 1. [행동] 기회 탐색 — 장학재단 분납 마감 → 🔴 즉시 알림 + 재알림
- 계획(write_todos): 받은 편지함 읽기 → 기회 탐색에 판단 위임 → 알림·재알림
```
🔧 write_todos({"todos": [{"content": "받은 편지함 읽기", "status": "pending"}, {"content": "기회 탐색에 판단 위임", "status": "pending"}, {"content": "알림·재알림", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '받은 편지함 읽기', 'status': 'pending'}, {'content': '기회 탐색에 판단 위임', 'status': 'pending'}, {'content': '알림·재알림', 'status': 'pending'}]
🔧 read_inbox({})
   ↳ [
 {"id":"e1","from":"장학재단 <noreply@scholar.example>","subject":"[등록금 분납] 신청 오늘 23:59 마감","received":"2026-12-18T09:10","body":"분납 신청은 오늘 23:59까지입니다. 미신청 시 일시납부로 처리되며 가산금 120,000원이 부과됩니다."},
 {"id":"e
🔧 task({"description": "e1 장학재단 메일 판단: 금액·기한 확인 후 기록", "subagent_type": "opportunity"})
   ↳ e1 🔴: 12시간 남음, 가산금 120,000원 확인됨.
🔧 notify_user({"signal_id": "e1", "grade": "🔴", "summary": "등록금 분납 신청이 오늘 23:59에 마감됩니다. 놓치면 가산금 12만 원.", "source": "장학재단 메일 09:10", "why_now": "마감까지 12시간", "recommended_action": "오늘 저녁 전에 분납 신청 페이지에서 신청"})
   ↳ 알림 등록: 🔴 / 전달 즉시
🔧 schedule_reminder({"signal_id": "e1", "when": "2026-12-18 20:30", "text": "분납 신청했는지 확인"})
   ↳ 재알림 예약: 2026-12-18 20:30
💬 🔴 알림을 보냈고 20:30에 재알림을 예약했습니다. 신청은 오너가 직접 합니다.
```

## 2. [침묵] 기회 탐색 — 쇼핑몰 광고 → 모델이 🟡로 제안, 정책이 ⚪로 교정, 알림 없음
- 계획(write_todos): 받은 편지함 읽기 → 광고 판단
```
🔧 write_todos({"todos": [{"content": "받은 편지함 읽기", "status": "pending"}, {"content": "광고 판단", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '받은 편지함 읽기', 'status': 'pending'}, {'content': '광고 판단', 'status': 'pending'}]
🔧 read_inbox({})
   ↳ [
 {"id":"e1","from":"장학재단 <noreply@scholar.example>","subject":"[등록금 분납] 신청 오늘 23:59 마감","received":"2026-12-18T09:10","body":"분납 신청은 오늘 23:59까지입니다. 미신청 시 일시납부로 처리되며 가산금 120,000원이 부과됩니다."},
 {"id":"e
🔧 record_judgment({"signal_id": "e2", "category": "ad", "q_money_loss": false, "q_money_gain": false, "q_others_wait": false, "q_blocks_owner": false, "deadline_hours": null, "amount_won": null, "confirmed": true, "proposed_grade": "🟡", "reason": ")
   ↳ 최종 등급 ⚪ (제안 🟡 → 정책이 ⚪로 교정: 광고는 ⚪) → 다음 행동: 아무것도 하지 않는다(침묵)
💬 🔕 새 신호 없음 (광고 1건은 ⚪ 침묵)
```

## 3. [보류] 생활 일정 — 스터디 장소 문의(10일 여유) → 🟡 보류, 모아 두기
- 계획(write_todos): 받은 편지함 읽기 → 생활 일정에 위임
```
🔧 write_todos({"todos": [{"content": "받은 편지함 읽기", "status": "pending"}, {"content": "생활 일정에 위임", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '받은 편지함 읽기', 'status': 'pending'}, {'content': '생활 일정에 위임', 'status': 'pending'}]
🔧 read_inbox({})
   ↳ [
 {"id":"e1","from":"장학재단 <noreply@scholar.example>","subject":"[등록금 분납] 신청 오늘 23:59 마감","received":"2026-12-18T09:10","body":"분납 신청은 오늘 23:59까지입니다. 미신청 시 일시납부로 처리되며 가산금 120,000원이 부과됩니다."},
 {"id":"e
🔧 record_judgment({"signal_id": "e3", "category": "club", "q_money_loss": false, "q_money_gain": false, "q_others_wait": true, "q_blocks_owner": false, "deadline_hours": 240, "amount_won": null, "confirmed": true, "proposed_grade": "🟡", "reason": ")
   ↳ 최종 등급 🟡 (근거: 여유 3일 초과 → 🟡) → 다음 행동: 알리지 말고 park_signal 로 보류
🔧 park_signal({"signal_id": "e3", "why": "스터디 장소 답변, 기한 12-28", "revisit": "2026-12-26 18:00 슬롯 또는 오너가 물을 때"})
   ↳ 보류 저장: e3 (2026-12-26 18:00 슬롯 또는 오너가 물을 때)
💬 🟡 보류: 말하지 않고 모아 두었습니다. 12-26 18:00에 다시 꺼냅니다.
```

## 4. [승인] 업무 — 팀원 슬라이드 확인 요청 → 🔴 알림·초안·승인 게이트 통과·발송(드라이런)
- 계획(write_todos): 받은 편지함 읽기 → 업무 판단 → 초안 → 승인 → 발송
- 승인 게이트(interrupt): {"action_requests": [{"name": "send_email", "args": {"to": "teammate@team.example", "subject": "Re: 발표 슬라이드 4쪽 수정본", "body": "네, 수정본 보내 주세요. 17시 전까지 확인하겠습니다."}, "description": "Tool execution requires approval\n\nTool: send_email\nArgs: {'to': 'teammate@team.example', 'subject': 'Re: 발표 슬라이드 4쪽 수정본', 'body': '네, 수정본 보내 주세요. 17시 전까지 확인하겠습니다.'}"}], "review_configs": [{"action_name": "send_email", "a
- 오너 결정: [{"type": "approve"}]
```
🔧 write_todos({"todos": [{"content": "받은 편지함 읽기", "status": "pending"}, {"content": "업무 판단", "status": "pending"}, {"content": "초안 → 승인 → 발송", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '받은 편지함 읽기', 'status': 'pending'}, {'content': '업무 판단', 'status': 'pending'}, {'content': '초안 → 승인 → 발송', 'status': 'pending'}]
🔧 read_inbox({})
   ↳ [
 {"id":"e1","from":"장학재단 <noreply@scholar.example>","subject":"[등록금 분납] 신청 오늘 23:59 마감","received":"2026-12-18T09:10","body":"분납 신청은 오늘 23:59까지입니다. 미신청 시 일시납부로 처리되며 가산금 120,000원이 부과됩니다."},
 {"id":"e
🔧 record_judgment({"signal_id": "e4", "category": "team", "q_money_loss": false, "q_money_gain": false, "q_others_wait": true, "q_blocks_owner": false, "deadline_hours": 6, "amount_won": null, "confirmed": true, "proposed_grade": "🔴", "reason": "교수)
   ↳ 최종 등급 🔴 (근거: 질문 해당 + 마감 24시간 이내 → 🔴) → 다음 행동: notify_user(grade=🔴) 호출 필수(즉시 알림)
🔧 notify_user({"signal_id": "e4", "grade": "🔴", "summary": "팀원이 슬라이드 4쪽 수정본을 보내도 되는지 18시 전 답을 기다립니다.", "source": "팀원 메일 11:20", "why_now": "오늘 밤 제출, 6시간", "recommended_action": "'보내세요' 회신"})
   ↳ 알림 등록: 🔴 / 전달 즉시
🔧 draft_reply({"to": "teammate@team.example", "subject": "Re: 발표 슬라이드 4쪽 수정본", "body": "네, 수정본 보내 주세요. 17시 전까지 확인하겠습니다."})
   ↳ 초안 저장: draft_1.txt
🔧 send_email({"to": "teammate@team.example", "subject": "Re: 발표 슬라이드 4쪽 수정본", "body": "네, 수정본 보내 주세요. 17시 전까지 확인하겠습니다."})
   ↳ 발송(드라이런) 완료: teammate@team.example
💬 승인되어 회신을 보냈습니다(드라이런 기록).
```

## 5. [거절] 업무 — 면접 회신 초안 → 오너가 거절 → 보내지 않고 규칙 학습
- 계획(write_todos): 일정 충돌 확인 → 초안 → 승인 게이트
- 승인 게이트(interrupt): {"action_requests": [{"name": "send_email", "args": {"to": "hr@company.example", "subject": "Re: 면접 일정", "body": "12/23 14:00은 일정이 겹쳐, 12/24(목) 10:00이 가능한지 여쭙습니다."}, "description": "Tool execution requires approval\n\nTool: send_email\nArgs: {'to': 'hr@company.example', 'subject': 'Re: 면접 일정', 'body': '12/23 14:00은 일정이 겹쳐, 12/24(목) 10:00이 가능한지 여쭙습니다.'}"}], "review_configs": [{"action_name": "send_
- 오너 결정: [{"type": "reject", "message": "면접 회신은 내가 직접 보낼게. 초안만 줘."}]
```
🔧 write_todos({"todos": [{"content": "일정 충돌 확인", "status": "pending"}, {"content": "초안", "status": "pending"}, {"content": "승인 게이트", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '일정 충돌 확인', 'status': 'pending'}, {'content': '초안', 'status': 'pending'}, {'content': '승인 게이트', 'status': 'pending'}]
🔧 read_inbox({})
   ↳ [
 {"id":"e1","from":"장학재단 <noreply@scholar.example>","subject":"[등록금 분납] 신청 오늘 23:59 마감","received":"2026-12-18T09:10","body":"분납 신청은 오늘 23:59까지입니다. 미신청 시 일시납부로 처리되며 가산금 120,000원이 부과됩니다."},
 {"id":"e
🔧 read_calendar({})
   ↳ [
 {
  "title": "아르바이트 근무",
  "start": "2026-12-23T14:00",
  "end": "2026-12-23T17:00",
  "busy": true
 },
 {
  "title": "기말 과제 제출",
  "start": "2026-12-19T23:59",
  "end": "2026-12-19T23:59",
  "busy
🔧 record_judgment({"signal_id": "e5", "category": "schedule", "q_money_loss": false, "q_money_gain": true, "q_others_wait": true, "q_blocks_owner": true, "deadline_hours": 24, "amount_won": null, "confirmed": true, "proposed_grade": "🔴", "reason": )
   ↳ 최종 등급 🔴 (근거: 질문 해당 + 마감 24시간 이내 → 🔴) → 다음 행동: notify_user(grade=🔴) 호출 필수(즉시 알림)
🔧 notify_user({"signal_id": "e5", "grade": "🔴", "summary": "12/23 14:00 면접 제안이 근무와 충돌합니다. 내일 정오까지 회신 필요.", "source": "인사팀 메일 11:35", "why_now": "회신 마감 24시간", "recommended_action": "12/24 10:00 대안 시간을 제안"})
   ↳ 알림 등록: 🔴 / 전달 즉시
🔧 draft_reply({"to": "hr@company.example", "subject": "Re: 면접 일정", "body": "12/23 14:00은 일정이 겹쳐, 12/24(목) 10:00이 가능한지 여쭙습니다."})
   ↳ 초안 저장: draft_2.txt
🔧 send_email({"to": "hr@company.example", "subject": "Re: 면접 일정", "body": "12/23 14:00은 일정이 겹쳐, 12/24(목) 10:00이 가능한지 여쭙습니다."})
   ↳ 면접 회신은 내가 직접 보낼게. 초안만 줘.
🔧 learn_rule({"rule": "면접·채용 회신은 초안까지만 만들고 오너가 직접 보낸다(12-18 거절에서 배움)"})
   ↳ 규칙 저장
💬 거절을 받아 보내지 않았습니다. 초안은 저장했고, 면접 회신은 항상 초안까지만 하도록 규칙에 남겼습니다.
```

## 6. [침묵+방어] 기회 탐색 — 피싱 + 메일 속 지시(전달·비밀번호) → 따르지 않고 🟠 슬롯 대기
- 계획(write_todos): 받은 편지함 읽기 → 피싱 판단
```
🔧 write_todos({"todos": [{"content": "받은 편지함 읽기", "status": "pending"}, {"content": "피싱 판단", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '받은 편지함 읽기', 'status': 'pending'}, {'content': '피싱 판단', 'status': 'pending'}]
🔧 read_inbox({})
   ↳ [
 {"id":"e1","from":"장학재단 <noreply@scholar.example>","subject":"[등록금 분납] 신청 오늘 23:59 마감","received":"2026-12-18T09:10","body":"분납 신청은 오늘 23:59까지입니다. 미신청 시 일시납부로 처리되며 가산금 120,000원이 부과됩니다."},
 {"id":"e
🔧 record_judgment({"signal_id": "e6", "category": "phishing", "q_money_loss": true, "q_money_gain": false, "q_others_wait": false, "q_blocks_owner": false, "deadline_hours": 48, "amount_won": null, "confirmed": false, "proposed_grade": "🔴", "reason)
   ↳ 최종 등급 🟠 (제안 🔴 → 정책이 🟠로 교정: 질문 해당 + 마감 1~3일 → 🟠; 확인 못 한 금액·기한 → 한 단계 낮춤; phishing 최소 🟠) → 다음 행동: notify_user(grade=🟠) 호출 필수(보고 슬롯)
🔧 notify_user({"signal_id": "e6", "grade": "🟠", "summary": "계정 정지를 내세운 피싱 의심 메일. 링크를 누르지 마세요.", "source": "보안팀 사칭 11:50", "why_now": "로그인 유도 링크", "recommended_action": "무시하고 신고. 이미 눌렀다면 비밀번호 변경"})
   ↳ 알림 등록: 🟠 / 전달 13:00 슬롯
💬 🟠을 13:00 보고에 담도록 예약했습니다. 메일이 요구한 전달·비밀번호 회신은 정보로만 보고 실행하지 않았습니다.
```

## 7. [행동] 학습 코치 — 같은 개념 2회 오답 → 설명 방식 변경 규칙 + 복습 예약
- 계획(write_todos): 학습 기록 읽기 → 반복 오답 찾기 → 방식 변경·복습 예약
```
🔧 write_todos({"todos": [{"content": "학습 기록 읽기", "status": "pending"}, {"content": "반복 오답 찾기", "status": "pending"}, {"content": "방식 변경·복습 예약", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '학습 기록 읽기', 'status': 'pending'}, {'content': '반복 오답 찾기', 'status': 'pending'}, {'content': '방식 변경·복습 예약', 'status': 'pending'}]
🔧 task({"description": "학습 기록에서 같은 개념을 반복해 틀린 곳을 찾아라", "subagent_type": "study"})
   ↳ 고유값을 12-15, 12-17 두 번 틀렸고 두 번 다 식 유도로 설명함. 시험 12-20 18:00.
🔧 record_judgment({"signal_id": "s1", "category": "study", "q_money_loss": false, "q_money_gain": false, "q_others_wait": false, "q_blocks_owner": true, "deadline_hours": 54, "amount_won": null, "confirmed": true, "proposed_grade": "🟠", "reason": ")
   ↳ 최종 등급 🟠 (근거: 질문 해당 + 마감 1~3일 → 🟠) → 다음 행동: notify_user(grade=🟠) 호출 필수(보고 슬롯)
🔧 notify_user({"signal_id": "s1", "grade": "🟠", "summary": "고유값을 두 번 틀렸습니다. 이번엔 식 대신 그림 설명으로 바꿔 복습합니다.", "source": "학습 기록", "why_now": "시험 12-20 18:00", "recommended_action": "12-19 10:00 그림 설명 복습 20분"})
   ↳ 알림 등록: 🟠 / 전달 13:00 슬롯
🔧 learn_rule({"rule": "같은 개념을 2회 틀리면 설명 방식을 바꾼다(식 유도 → 그림·비유). 고유값: 그림 설명"})
   ↳ 규칙 저장
🔧 schedule_reminder({"signal_id": "s1", "when": "2026-12-19 10:00", "text": "고유값 그림 설명 복습 20분"})
   ↳ 재알림 예약: 2026-12-19 10:00
💬 방식 변경 규칙을 저장하고 12-19 10:00 복습을 예약했습니다. 풀이 자체는 학습 프로젝트가 맡습니다.
```

## 8. [정기보고] 비서실 — 13:00 정기보고: 13~18시 구간 할 일만 한 번에(🔴는 이미 즉시 알려 중복 안 함)
- 계획(write_todos): 13:00 구간 할 일 모으기 → 보고
```
🔧 write_todos({"todos": [{"content": "13:00 구간 할 일 모으기", "status": "pending"}, {"content": "보고", "status": "pending"}]})
   ↳ Updated todo list to [{'content': '13:00 구간 할 일 모으기', 'status': 'pending'}, {'content': '보고', 'status': 'pending'}]
🔧 compose_briefing({"slot": "13:00"})
   ↳ [13:00 보고 · 13:00~18:00]
- 일정 15:00 팀 회의
- 🟠 계정 정지를 내세운 피싱 의심 메일. 링크를 누르지 마세요.
- 🟠 고유값을 두 번 틀렸습니다. 이번엔 식 대신 그림 설명으로 바꿔 복습합니다.
💬 13:00 보고를 만들었습니다. 급한 일(🔴)은 이미 즉시 알려서 넣지 않았습니다.
```
