"""등급 정책 — LLM이 제안한 등급을 규칙으로 검증한다. LLM 없음."""
from datetime import datetime, time

LV = ["⚪", "🟡", "🟠", "🔴"]
FLOOR = {"scholarship": "🟠", "aid": "🟠", "housing": "🟠", "payment_fail": "🟠",
         "phishing": "🟠", "nextcircle": "🟠"}
SLOTS = [time(7, 30), time(13, 0), time(18, 0)]   # 아침·점심·저녁 3회 보고
WINDOWS = {"07:30": ("기상~13:00", time(0, 0), time(13, 0)), "13:00": ("13:00~18:00", time(13, 0), time(18, 0)), "18:00": ("18:00~취침", time(18, 0), time(23, 59))}


def grade(any_q: bool, deadline_h, amount_won, confirmed: bool, category: str):
    notes = []
    if category == "ad" and not any_q:
        return "⚪", ["광고는 ⚪"]
    if category == "ad":      # 광고라는 분류와 네 질문이 어긋남 → 분류를 믿지 않고 질문으로 판단
        notes.append("광고로 분류됐지만 질문에 해당 → 분류 무시하고 재판단")
    if not any_q:
        g = 0
    elif deadline_h is not None and deadline_h <= 24:
        g = 3; notes.append("질문 해당 + 마감 24시간 이내 → 🔴")
    elif deadline_h is not None and deadline_h <= 72:
        g = 2; notes.append("질문 해당 + 마감 1~3일 → 🟠")
    else:
        g = 1
        notes.append("여유 3일 초과 → 🟡")
    if any_q and amount_won is not None and amount_won < 10000 and g > 1:
        g = 1; notes.append("1만 원 미만 → 🟡")
    if not confirmed and g > 0:
        g -= 1; notes.append("확인 못 한 금액·기한 → 한 단계 낮춤")
    f = FLOOR.get(category)
    if f and g < LV.index(f):
        g = LV.index(f); notes.append(f"{category} 최소 {f}")
    return LV[g], notes


def quiet(now: datetime, busy: bool) -> bool:
    t = now.time()
    return busy or time(0, 30) <= t < time(7, 30)


def next_slot(now: datetime) -> str:
    for s in SLOTS:
        if now.time() <= s:
            return s.strftime("%H:%M")
    return "다음 날 07:30"
