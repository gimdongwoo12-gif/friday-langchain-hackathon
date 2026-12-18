"""오프라인 재현용 스크립트 모델. 실제 LLM이 아니다 — 도구 호출 순서를 미리 정해 두고
Deep Agents 하네스(계획·도구·승인 게이트·상태)가 그대로 동작하는지 재현한다."""
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class ScriptedChatModel(BaseChatModel):
    script: list
    i: int = 0

    @property
    def _llm_type(self):
        return "scripted"

    def bind_tools(self, tools, **kw):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kw):
        m = self.script[self.i] if self.i < len(self.script) else AIMessage(content="(스크립트 끝)")
        self.i += 1
        return ChatResult(generations=[ChatGeneration(message=m)])
