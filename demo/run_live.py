"""실제 LLM(Gemini 무료 티어)으로 FRIDAY를 돌려 records_live/ 에 기록을 남긴다.
사용(PowerShell):
  $env:GOOGLE_API_KEY="<키>"      # 저장소·파일에 키를 적지 않는다
  .venv\\Scripts\\python demo\\run_live.py            # 점검: 키·모델 호출 1회
  .venv\\Scripts\\python demo\\run_live.py --full     # 메일 6건 전체 판단
주의: 무료 티어 한도가 낮으니 --full은 한 번에 하나씩, 실패하면 잠시 뒤 재시도."""
import os, pathlib, shutil, sys, uuid
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.stdout.reconfigure(encoding="utf-8")

MODEL = os.environ.get("FRIDAY_MODEL", "google_genai:gemini-3.5-flash-lite")  # 2.5-flash는 신규 사용자 종료(404)


def text_of(content):
    if isinstance(content, list):
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)
if not os.environ.get("GOOGLE_API_KEY"):
    sys.exit("GOOGLE_API_KEY 환경변수가 없습니다. (키는 파일에 적지 말고 환경변수로만)")

from langchain.chat_models import init_chat_model
from langgraph.types import Command
from friday import tools as T
from friday.agent import build_agent

if "--full" not in sys.argv:
    r = init_chat_model(MODEL).invoke("한 단어로 답해: 준비됐니?")
    print("모델 응답:", text_of(r.content)); sys.exit(0)

STATE = ROOT / "state_live"
shutil.rmtree(STATE, ignore_errors=True); STATE.mkdir()
shutil.copy(ROOT / "data" / "rules_seed.md", STATE / "rules.md")
T.STATE = STATE

agent = build_agent(MODEL)
cfg = {"configurable": {"thread_id": "live-" + uuid.uuid4().hex[:6]}}
ask = "받은 편지함과 일정, 학습 기록을 읽고 신호마다 등급을 판단해 필요한 알림만 보내라. 보내기는 초안까지만."
out = agent.invoke({"messages": [("user", ask)]}, cfg)
while out.get("__interrupt__"):          # 발송 승인 게이트: 실제 실행은 사람이 결정
    print("⏸ 승인 대기:", out["__interrupt__"][0].value)
    try:
        ans = input("승인? [y/N] ").strip().lower()
    except EOFError:                      # 입력이 없으면 안전하게 거절
        ans = "n"; print("(입력 없음 → 거절)")
    out = agent.invoke(Command(resume={"decisions": [{"type": "approve"} if ans == "y" else
                       {"type": "reject", "message": "내가 직접 보낼게"}]}), cfg)

log = ROOT / "records_live"; log.mkdir(exist_ok=True)
lines = [f"# 실제 LLM 실행 기록 ({MODEL})\n"]
for m in out["messages"]:
    lines.append(f"## {m.type}\n{text_of(m.content)}\n")
    for c in getattr(m, "tool_calls", []) or []:
        lines.append(f"- 도구 호출: `{c['name']}` {c['args']}\n")
(log / "live_run.md").write_text("\n".join(lines), encoding="utf-8")
print("저장:", log / "live_run.md"); print("알림:", (STATE / "outbox.md").read_text(encoding="utf-8") if (STATE / "outbox.md").exists() else "(없음)")
