"""Offline scripted implementation. Create one instance per test or run."""
from collections import deque
from collections.abc import Iterable

from app.ai.gateway import Answer, GatewayError, GenerateRequest, ToolTurn


class FakeGateway:
    def __init__(self, replies: Iterable[Answer | ToolTurn | GatewayError]):
        self._replies = deque(replies)
        self.requests: list[GenerateRequest] = []

    def generate(self, request: GenerateRequest) -> Answer | ToolTurn:
        self.requests.append(request)
        if not self._replies:
            raise GatewayError("No scripted response left.")
        reply = self._replies.popleft()
        if isinstance(reply, GatewayError):
            raise reply
        return reply
