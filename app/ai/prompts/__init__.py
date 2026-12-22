"""Reviewed assistant instructions. Publish changes under a new version."""
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from pathlib import Path
from typing import Literal


PromptVersion = Literal["v1", "v2", "v3"]

# Digests cover the UTF-8 text delivered to the gateway, with LF line endings.
_DIGESTS = {
    "v1": "4cef9bc8bd838e67c099adb9d27fb5f0a472dfc61b438cd4670a732b2e5c7d74",
    "v2": "d165467cedaf188cd78a48d486924502923d0189fafe1c4723b7fedb1ffd8e7d",
    "v3": "c333babb9381875577b41eaecd6ae14ae98067777226f05e3aedc49676824e8d",
}


@dataclass(frozen=True)
class Prompt:
    version: PromptVersion
    digest: str
    instructions: str


@cache
def get_prompt(version: PromptVersion) -> Prompt:
    if version not in _DIGESTS:
        raise RuntimeError("Unknown assistant prompt version.")

    instructions = Path(__file__).with_name(f"{version}.txt").read_text(encoding="utf-8")
    digest = sha256(instructions.encode("utf-8")).hexdigest()
    if digest != _DIGESTS[version]:
        raise RuntimeError("Assistant prompt content does not match its version.")
    return Prompt(version, digest, instructions)
