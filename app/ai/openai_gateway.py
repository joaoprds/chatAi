"""Translate the ChatAI contract to and from the OpenAI Responses API."""
from openai import APIError, APITimeoutError, OpenAI

from app.ai.gateway import (
    Answer, GatewayError, GatewayTimeout, GenerateRequest, InvalidReply,
    Message, ToolCall, ToolResult, ToolTurn,
)


def _input_items(request: GenerateRequest) -> list[dict]:
    items = []
    for message in request.messages:
        if isinstance(message, Message):
            items.append(message.model_dump())
        elif isinstance(message, ToolResult):
            items.append({"type": "function_call_output", **message.model_dump()})
        else:
            # Replay the complete output, including any required reasoning items.
            items.extend(message.continuation)
    return items


class OpenAIGateway:
    def __init__(self, client: OpenAI, model: str):
        self.client = client
        self.model = model

    def generate(self, request: GenerateRequest) -> Answer | ToolTurn:
        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=request.instructions,
                input=_input_items(request),
                tools=[
                    {"type": "function", "strict": True, **tool.model_dump()}
                    for tool in request.tools
                ],
            )
            if response.status != "completed":
                raise InvalidReply("Model response was not completed.")
            items = [item.model_dump(mode="json", exclude_none=True) for item in response.output]
            calls = [
                ToolCall(call_id=item["call_id"], name=item["name"], arguments=item["arguments"])
                for item in items if item["type"] == "function_call"
            ]
            if calls:
                if len({call.call_id for call in calls}) != len(calls):
                    raise InvalidReply("Duplicate tool call identifier.")
                return ToolTurn(calls=calls, continuation=items)
            return Answer(text=response.output_text)
        except APITimeoutError:
            raise GatewayTimeout("Model request timed out.") from None
        except APIError:
            raise GatewayError("Model provider request failed.") from None
        except (KeyError, TypeError, AttributeError, ValueError):
            raise InvalidReply("Invalid model response.") from None
