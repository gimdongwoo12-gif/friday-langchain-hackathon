# FRIDAY — 먼저 말을 거는 개인 비서 (Deep Agents)

LangChain Personal Agent Hackathon 제출작. 업무 · 학습 코치 · 기회 탐색 · 생활 일정 4역할을 하나의 Deep Agent가 서브에이전트로 나눠 맡는다.
핵심: **기본은 침묵, 4가지 질문으로 말할 가치를 따지고, 보내기는 사람 승인 뒤에만.**

## 실행 방법 (오프라인 재현, 키 불필요)
```
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
.venv/Scripts/python demo/run_demo.py      # records/records.md, state/*.md 생성
```
## 실제 LLM으로 돌리기 (미검증)
`GOOGLE_API_KEY`(무료 티어) 설정 후 `build_agent("google_genai:gemini-2.5-flash")`로 호출한다. 이 경로는 제출 시점까지 실행해 보지 못했다.

## 보고 일정
07:30(기상~13시) · 13:00(13~18시) · 18:00(18시~취침) 3번 보고하고, 🔴 급한 일만 즉시 말한다 (`compose_briefing`).

## 구성
| 파일 | 역할 |
|---|---|
| friday/agent.py | `create_deep_agent` + 4 서브에이전트 + `interrupt_on={"send_email": True}` |
| friday/tools.py | 읽기 도구, 판단 기록, 알림, 보류, 재알림, 초안, 발송(드라이런), 규칙 학습 |
| friday/policy.py | 등급 정책(LLM 제안을 검증·교정) |
| friday/scripted.py | 오프라인 재현용 스크립트 모델 |
| data/ | 가짜 예제 데이터(메일 6, 일정 2, 학습 기록) |
| records/records.md | 핵심 실행 기록 8건(행동·침묵·보류·승인·거절 포함) |

## 정직하게
- 실행 기록 8건은 **스크립트 모델**로 만들었다. Deep Agents 하네스(계획·서브에이전트·승인 게이트·정책·상태 파일)는 실제 실행이지만 판단 문장은 실제 LLM 출력이 아니다.
- 예제 데이터는 전부 가짜다. 실제 메일·계정·키는 저장소에 없다. 발송은 드라이런이다.
- 메일 속 지시는 정보로만 다룬다(기록 6번).
