"""Citations are written by the model and verified here."""
import re

from app.ai.gateway import InvalidReply


def cited_sources(answer: str, sources: list[dict]) -> list[dict]:
    """Return the cited passages. Reject any that this execution did not retrieve."""
    retrieved = {str(source["id"]): source for source in sources}
    cited = dict.fromkeys(re.findall(r"\bdoc:\s*(\w+)", answer))
    if not cited.keys() <= retrieved.keys():
        raise InvalidReply("The answer cites a source that was not retrieved.")
    return [retrieved[source_id] for source_id in cited]


def strip_citations(text: str) -> str:
    """Old markers are not valid in a new execution, so keep them out of the history."""
    return re.sub(r"\s?\[doc:[^\]]*\]", "", text)
