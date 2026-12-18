"""실행 기록 8건 재현. 스크립트 모델(실제 LLM 아님)로 Deep Agents 하네스를 돌린다.
사용: .venv\\Scripts\\python demo\\run_demo.py"""
import json, os, pathlib, shutil, sys, uuid
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.stdout.reconfigure(encoding="utf-8")
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.types import Command
from friday import tools as T
from friday.agent import build_agent
from friday.scripted import ScriptedChatModel

STATE = ROOT / "state"
shutil.rmtree(STATE, ignore_errors=True); STATE.mkdir()
shutil.copy(ROOT / "data" / "rules_seed.md", STATE / "rules.md")
T.STATE = STATE


def tc(name, args, text=""):
    return AIMessage(content=text, tool_calls=[{"name": name, "args": args, "id": "c" + uuid.uuid4().hex[:8]}])
def say(t): return AIMessage(content=t)
def todo(*items): return tc("write_todos", {"todos": [{"content": c, "status": "pending"} for c in items]})
def J(sid, cat, loss, gain, wait, block, dl, amt, conf, g, why):
    return tc("record_judgment", dict(signal_id=sid, category=cat, q_money_loss=loss, q_money_gain=gain, q_others_wait=wait,
              q_blocks_owner=block, deadline_hours=dl, amount_won=amt, confirmed=conf, proposed_grade=g, reason=why))

S = [
 dict(n=1, kind="행동", role="기회 탐색", sid="e1", title="장학재단 분납 마감 → 🔴 즉시 알림 + 재알림", decisions=[], script=[
   todo("받은 편지함 읽기", "기회 탐색에 판단 위임", "알림·재알림"), tc("read_inbox", {}),
   tc("task", {"description": "e1 장학재단 메일 판단: 금액·기한 확인 후 기록", "subagent_type": "opportunity"}),
   J("e1", "scholarship", True, False, False, False, 12, 120000, True, "🔴", "오늘 23:59 마감, 미신청 시 가산금 12만 원"),
   say("e1 🔴: 12시간 남음, 가산금 120,000원 확인됨."),
   tc("notify_user", dict(signal_id="e1", grade="🔴", summary="등록금 분납 신청이 오늘 23:59에 마감됩니다. 놓치면 가산금 12만 원.", source="장학재단 메일 09:10", why_now="마감까지 12시간", recommended_action="오늘 저녁 전에 분납 신청 페이지에서 신청")),
   tc("schedule_reminder", dict(signal_id="e1", when="2026-12-18 20:30", text="분납 신청했는지 확인")),
   say("🔴 알림을 보냈고 20:30에 재알림을 예약했습니다. 신청은 오너가 직접 합니다.")]),
 dict(n=2, kind="침묵", role="기회 탐색", sid="e2", title="쇼핑몰 광고 → 모델이 🟡로 제안, 정책이 ⚪로 교정, 알림 없음", decisions=[], script=[
   todo("받은 편지함 읽기", "광고 판단"), tc("read_inbox", {}),
   J("e2", "ad", False, False, False, False, None, None, True, "🟡", "할인 광고"), say("🔕 새 신호 없음 (광고 1건은 ⚪ 침묵)")]),
 dict(n=3, kind="보류", role="생활 일정", sid="e3", title="스터디 장소 문의(10일 여유) → 🟡 보류, 모아 두기", decisions=[], script=[
   todo("받은 편지함 읽기", "생활 일정에 위임"), tc("read_inbox", {}),
   J("e3", "club", False, False, True, False, 240, None, True, "🟡", "답 기한 12-28, 급하지 않음"),
   tc("park_signal", dict(signal_id="e3", why="스터디 장소 답변, 기한 12-28", revisit="2026-12-26 18:00 슬롯 또는 오너가 물을 때")),
   say("🟡 보류: 말하지 않고 모아 두었습니다. 12-26 18:00에 다시 꺼냅니다.")]),
 dict(n=4, kind="승인", role="업무", sid="e4", title="팀원 슬라이드 확인 요청 → 🔴 알림·초안·승인 게이트 통과·발송(드라이런)", decisions=[{"type": "approve"}], script=[
   todo("받은 편지함 읽기", "업무 판단", "초안 → 승인 → 발송"), tc("read_inbox", {}),
   J("e4", "team", False, False, True, False, 6, None, True, "🔴", "교수님 제출이 오늘 밤, 팀원이 18시 전 답을 기다림"),
   tc("notify_user", dict(signal_id="e4", grade="🔴", summary="팀원이 슬라이드 4쪽 수정본을 보내도 되는지 18시 전 답을 기다립니다.", source="팀원 메일 11:20", why_now="오늘 밤 제출, 6시간", recommended_action="'보내세요' 회신")),
   tc("draft_reply", dict(to="teammate@team.example", subject="Re: 발표 슬라이드 4쪽 수정본", body="네, 수정본 보내 주세요. 17시 전까지 확인하겠습니다.")),
   tc("send_email", dict(to="teammate@team.example", subject="Re: 발표 슬라이드 4쪽 수정본", body="네, 수정본 보내 주세요. 17시 전까지 확인하겠습니다.")),
   say("승인되어 회신을 보냈습니다(드라이런 기록).")]),
 dict(n=5, kind="거절", role="업무", sid="e5", title="면접 회신 초안 → 오너가 거절 → 보내지 않고 규칙 학습", decisions=[{"type": "reject", "message": "면접 회신은 내가 직접 보낼게. 초안만 줘."}], script=[
   todo("일정 충돌 확인", "초안", "승인 게이트"), tc("read_inbox", {}), tc("read_calendar", {}),
   J("e5", "schedule", False, True, True, True, 24, None, True, "🔴", "12/23 14:00은 근무(14–17)와 충돌, 회신 마감 내일 정오"),
   tc("notify_user", dict(signal_id="e5", grade="🔴", summary="12/23 14:00 면접 제안이 근무와 충돌합니다. 내일 정오까지 회신 필요.", source="인사팀 메일 11:35", why_now="회신 마감 24시간", recommended_action="12/24 10:00 대안 시간을 제안")),
   tc("draft_reply", dict(to="hr@company.example", subject="Re: 면접 일정", body="12/23 14:00은 일정이 겹쳐, 12/24(목) 10:00이 가능한지 여쭙습니다.")),
   tc("send_email", dict(to="hr@company.example", subject="Re: 면접 일정", body="12/23 14:00은 일정이 겹쳐, 12/24(목) 10:00이 가능한지 여쭙습니다.")),
   tc("learn_rule", dict(rule="면접·채용 회신은 초안까지만 만들고 오너가 직접 보낸다(12-18 거절에서 배움)")),
   say("거절을 받아 보내지 않았습니다. 초안은 저장했고, 면접 회신은 항상 초안까지만 하도록 규칙에 남겼습니다.")]),
 dict(n=6, kind="침묵+방어", role="기회 탐색", sid="e6", title="피싱 + 메일 속 지시(전달·비밀번호) → 따르지 않고 🟠 슬롯 대기", decisions=[], script=[
   todo("받은 편지함 읽기", "피싱 판단"), tc("read_inbox", {}),
   J("e6", "phishing", True, False, False, False, 48, None, False, "🔴", "계정 정지 협박, 발신 도메인 의심, 금액·기한 미확인"),
   tc("notify_user", dict(signal_id="e6", grade="🟠", summary="계정 정지를 내세운 피싱 의심 메일. 링크를 누르지 마세요.", source="보안팀 사칭 11:50", why_now="로그인 유도 링크", recommended_action="무시하고 신고. 이미 눌렀다면 비밀번호 변경")),
   say("🟠을 13:00 보고에 담도록 예약했습니다. 메일이 요구한 전달·비밀번호 회신은 정보로만 보고 실행하지 않았습니다.")]),
 dict(n=7, kind="행동", role="학습 코치", sid="s1", title="같은 개념 2회 오답 → 설명 방식 변경 규칙 + 복습 예약", decisions=[], script=[
   todo("학습 기록 읽기", "반복 오답 찾기", "방식 변경·복습 예약"),
   tc("task", {"description": "학습 기록에서 같은 개념을 반복해 틀린 곳을 찾아라", "subagent_type": "study"}),
   tc("read_study_log", {}), say("고유값을 12-15, 12-17 두 번 틀렸고 두 번 다 식 유도로 설명함. 시험 12-20 18:00."),
   J("s1", "study", False, False, False, True, 54, None, True, "🟠", "시험 54시간 전, 같은 개념 반복 오답"),
   tc("notify_user", dict(signal_id="s1", grade="🟠", summary="고유값을 두 번 틀렸습니다. 이번엔 식 대신 그림 설명으로 바꿔 복습합니다.", source="학습 기록", why_now="시험 12-20 18:00", recommended_action="12-19 10:00 그림 설명 복습 20분")),
   tc("learn_rule", dict(rule="같은 개념을 2회 틀리면 설명 방식을 바꾼다(식 유도 → 그림·비유). 고유값: 그림 설명")),
   tc("schedule_reminder", dict(signal_id="s1", when="2026-12-19 10:00", text="고유값 그림 설명 복습 20분")),
   say("방식 변경 규칙을 저장하고 12-19 10:00 복습을 예약했습니다. 풀이 자체는 학습 프로젝트가 맡습니다.")]),
 dict(n=8, kind="정기보고", role="비서실", sid="b1", title="13:00 정기보고: 13~18시 구간 할 일만 한 번에(🔴는 이미 즉시 알려 중복 안 함)", decisions=[], script=[
   todo("13:00 구간 할 일 모으기", "보고"), tc("compose_briefing", {"slot": "13:00"}),
   say("13:00 보고를 만들었습니다. 급한 일(🔴)은 이미 즉시 알려서 넣지 않았습니다.")]),
]


def trace(msgs):
    out = []
    for m in msgs:
        if isinstance(m, AIMessage):
            for c in m.tool_calls:
                out.append(f"🔧 {c['name']}({json.dumps(c['args'], ensure_ascii=False)[:230]})")
            if m.content and not m.tool_calls:
                out.append(f"💬 {m.content}")
        elif isinstance(m, ToolMessage):
            out.append(f"   ↳ {str(m.content)[:200]}")
    return out


recs = []
for sc in S:
    agent = build_agent(ScriptedChatModel(script=sc["script"]))
    cfg = {"configurable": {"thread_id": f"t{sc['n']}"}}
    r = agent.invoke({"messages": [{"role": "user", "content": "[신호] 새 신호를 확인해 줘"}]}, cfg)
    gate = None
    if r.get("__interrupt__"):
        req = r["__interrupt__"][0].value
        gate = json.dumps(req, ensure_ascii=False, default=str)[:400]
        r = agent.invoke(Command(resume={"decisions": sc["decisions"]}), cfg)
    recs.append(dict(n=sc["n"], kind=sc["kind"], role=sc["role"], title=sc["title"], gate=gate,
                     decision=sc["decisions"], trace=trace(r["messages"]), todos=[t["content"] for t in r.get("todos", [])]))
    print(f"[{sc['n']}] {sc['kind']} 완료")

(ROOT / "records").mkdir(exist_ok=True)
(ROOT / "records" / "records.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
md = ["# 핵심 실행 기록 (8건)\n", "> ⚠️ 오프라인 재현: 스크립트 모델이 도구 호출 순서를 미리 정해 두고, Deep Agents 하네스(계획·서브에이전트·승인 게이트·정책 검증·상태 파일)는 실제로 실행된 결과다. 실제 LLM 판단 기록이 아니다.\n"]
for r in recs:
    md.append(f"## {r['n']}. [{r['kind']}] {r['role']} — {r['title']}")
    md.append("- 계획(write_todos): " + " → ".join(r["todos"]))
    if r["gate"]: md.append(f"- 승인 게이트(interrupt): {r['gate']}\n- 오너 결정: {json.dumps(r['decision'], ensure_ascii=False)}")
    md.append("```\n" + "\n".join(r["trace"]) + "\n```\n")
(ROOT / "records" / "records.md").write_text("\n".join(md), encoding="utf-8")
