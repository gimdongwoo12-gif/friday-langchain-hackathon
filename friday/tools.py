"""FRIDAY 도구. 보내기·결제·삭제·제출은 없다: send_email 은 드라이런(파일 기록)이고 승인 게이트 뒤에 있다."""
import json, os, pathlib
from datetime import datetime
from langchain_core.tools import tool
from . import policy

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STATE = pathlib.Path(os.environ.get("FRIDAY_STATE", ROOT / "state"))


def now() -> datetime:
    return datetime.fromisoformat(os.environ.get("FRIDAY_NOW", "2026-12-18T12:00"))


def _append(name: str, line: str):
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / name, "a", encoding="utf-8") as f:
        f.write(line.rstrip() + "\n")


@tool
def read_inbox() -> str:
    """받은 편지함(예제 데이터)을 읽는다. 읽기 전용."""
    return (DATA / "inbox.json").read_text(encoding="utf-8")


@tool
def read_calendar() -> str:
    """일정(예제 데이터)을 읽는다. 읽기 전용."""
    return (DATA / "calendar.json").read_text(encoding="utf-8")


@tool
def record_judgment(signal_id: str, category: str, q_money_loss: bool, q_money_gain: bool,
                    q_others_wait: bool, q_blocks_owner: bool, deadline_hours: float | None,
                    amount_won: int | None, confirmed: bool, proposed_grade: str, reason: str) -> str:
    """[판단] 표 한 줄을 기록하고 정책이 검증한 최종 등급을 돌려준다.
    category: ad(순수 광고·홍보만)|scholarship|aid|housing|payment_fail|phishing|nextcircle|schedule(면접·약속·일정 충돌)|team|club|study|other.
    네 질문(q_*)과 마감까지 남은 시간으로 등급을 제안하되, 최종 등급은 정책이 정한다.
    돌려주는 '다음 행동'을 반드시 따른다."""
    final, notes = policy.grade(any([q_money_loss, q_money_gain, q_others_wait, q_blocks_owner]),
                                deadline_hours, amount_won, confirmed, category)
    corrected = final != proposed_grade
    row = f"| {signal_id} | {category} | 손실{int(q_money_loss)} 이득{int(q_money_gain)} 대기{int(q_others_wait)} 지장{int(q_blocks_owner)} | {final} | {reason} |"
    _append("judgments.md", row)
    msg = f"최종 등급 {final}"
    if corrected:
        msg += f" (제안 {proposed_grade} → 정책이 {final}로 교정: {'; '.join(notes) or '질문 해당 없음'})"
    elif notes:
        msg += f" (근거: {'; '.join(notes)})"
    nxt = {"🔴": "notify_user(grade=🔴) 호출 필수(즉시 알림)", "🟠": "notify_user(grade=🟠) 호출 필수(보고 슬롯)",
           "🟡": "알리지 말고 park_signal 로 보류", "⚪": "아무것도 하지 않는다(침묵)"}[final]
    return msg + f" → 다음 행동: {nxt}"


@tool
def notify_user(signal_id: str, grade: str, summary: str, source: str, why_now: str, recommended_action: str) -> str:
    """오너에게 먼저 말을 건다. ⚪·🟡는 말하지 않고, 🟠는 07:30·13:00·18:00 보고 슬롯에, 🔴는 즉시. 근무·수업·새벽엔 🔴만."""
    jp = STATE / "judgments.md"          # 모델이 등급을 바꿔 보내도 기록된 최종 등급을 따른다
    if jp.exists():
        for ln in reversed(jp.read_text(encoding="utf-8").splitlines()):
            c = [x.strip() for x in ln.strip("|").split("|")]
            if len(c) >= 4 and c[0] == signal_id:
                grade = c[3]; break
    busy = any(e["busy"] and datetime.fromisoformat(e["start"]) <= now() <= datetime.fromisoformat(e["end"])
               for e in json.loads((DATA / "calendar.json").read_text(encoding="utf-8")))
    if grade in ("⚪", "🟡"):
        return f"거부: {grade}는 말하지 않는다(⚪ 침묵 / 🟡 물을 때만). park_signal 을 써라."
    if policy.quiet(now(), busy) and grade != "🔴":
        return "보류: 조용한 시간대라 🔴만 말한다. park_signal 로 모아 둔다."
    when = "즉시" if grade == "🔴" else policy.next_slot(now()) + " 슬롯"
    _append("outbox.md", f"[{grade}] ({when}) {summary}\n  출처: {source}\n  왜 지금: {why_now}\n  추천 행동: {recommended_action}\n  답장: 1 승인 · 2 수정 · 3 무시 · 4 나중에")
    return f"알림 등록: {grade} / 전달 {when}"


@tool
def park_signal(signal_id: str, why: str, revisit: str) -> str:
    """말하지 않고 모아 둔다(보류). revisit 시각이나 '물을 때'에 다시 꺼낸다."""
    _append("parked.md", f"- {signal_id}: {why} → 재확인 {revisit}")
    return f"보류 저장: {signal_id} ({revisit})"


@tool
def schedule_reminder(signal_id: str, when: str, text: str) -> str:
    """대표(오너)가 놓치지 않도록 재알림을 예약한다(파일 기록)."""
    _append("reminders.md", f"- {when} | {signal_id} | {text}")
    return f"재알림 예약: {when}"


@tool
def draft_reply(to: str, subject: str, body: str) -> str:
    """답장 초안을 파일로만 저장한다. 보내지 않는다."""
    d = STATE / "drafts"; d.mkdir(parents=True, exist_ok=True)
    p = d / f"draft_{len(list(d.glob('*.txt'))) + 1}.txt"
    p.write_text(f"To: {to}\nSubject: {subject}\n\n{body}\n", encoding="utf-8")
    return f"초안 저장: {p.name}"


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """메일을 보낸다(데모는 드라이런: state/sent.md 에 기록만, 실제 SMTP 없음). 항상 오너 승인 뒤에만 실행된다."""
    _append("sent.md", f"SENT(dry-run) → {to} | {subject}\n{body}\n---")
    return f"발송(드라이런) 완료: {to}"


@tool
def learn_rule(rule: str) -> str:
    """오너의 수정·거절에서 배운 규칙을 기억에 남긴다. 다음 판단부터 적용된다."""
    _append("rules.md", f"- {rule}")
    return "규칙 저장"


TOOLS = [read_inbox, read_calendar, record_judgment, notify_user, park_signal,
         schedule_reminder, draft_reply, send_email, learn_rule]


@tool
def read_study_log() -> str:
    """학습 기록(예제): 시험 일정과 틀린 개념, 그때 쓴 설명 방식. 읽기 전용."""
    return (DATA / "study_log.json").read_text(encoding="utf-8")


TOOLS.append(read_study_log)


@tool
def compose_briefing(slot: str) -> str:
    """정해진 보고 시각(07:30 / 13:00 / 18:00)의 구간 할 일을 모은다: 일정·재알림·대기 중인 🟠·보류. 급한 일(🔴)은 이미 즉시 알렸으므로 중복하지 않는다."""
    label, a, b = policy.WINDOWS[slot]
    day = now().date().isoformat()
    items = []
    for e in json.loads((DATA / "calendar.json").read_text(encoding="utf-8")):
        d = datetime.fromisoformat(e["start"])
        if d.date().isoformat() == day and a <= d.time() < b:
            items.append(f"일정 {d:%H:%M} {e['title']}")
    rem = STATE / "reminders.md"
    if rem.exists():
        for ln in rem.read_text(encoding="utf-8").splitlines():
            t = ln.strip("- ").split(" | ")
            if t[0].startswith(day) and a <= datetime.fromisoformat(t[0].replace(" ", "T")).time() < b:
                items.append(f"재알림 {t[0][11:]} {t[2]}")
    ob = STATE / "outbox.md"
    if ob.exists():
        for ln in ob.read_text(encoding="utf-8").splitlines():
            if ln.startswith("[🟠]") and slot in ln.replace("13:00", "13:00"):
                items.append("🟠 " + ln.split(") ", 1)[1])
    pk = STATE / "parked.md"
    if pk.exists() and slot == "18:00":
        items += ["🟡 보류 " + ln[2:] for ln in pk.read_text(encoding="utf-8").splitlines()]
    body = "\n".join(f"- {i}" for i in items) or "- 새로 말할 일 없음"
    out = f"[{slot} 보고 · {label}]\n{body}"
    _append("briefings.md", out)
    return out


TOOLS.append(compose_briefing)
