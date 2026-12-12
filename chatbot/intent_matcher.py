"""Intent configuration loading, validation, and regex-based matching."""

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any

DEFAULT_INTENTS_PATH = Path(__file__).resolve().parent / "intents.json"


@dataclass(frozen=True)
class MatchResult:
    """Outcome of matching normalized text against configured intent rules."""

    intent: str
    priority: int
    matched_pattern: str | None = None


@dataclass(frozen=True)
class _CompiledRule:
    intent: str
    priority: int
    patterns: tuple[re.Pattern[str], ...]


def validate_intents_config(config: Any) -> dict[str, dict[str, Any]]:
    """Validate structure, types, and regex patterns of an intents mapping."""
    if not isinstance(config, dict) or not config:
        raise ValueError("Intents configuration must be a non-empty JSON object.")

    if "fallback" not in config:
        raise ValueError("Intents configuration must define a 'fallback' intent.")

    for intent_name, rule in config.items():
        if not isinstance(intent_name, str) or not intent_name.strip():
            raise ValueError("Every intent name must be a non-empty string.")
        if not isinstance(rule, dict):
            raise ValueError(f"Intent '{intent_name}' must map to an object.")

        priority = rule.get("priority")
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ValueError(f"Intent '{intent_name}' must have an integer 'priority'.")

        patterns = rule.get("patterns")
        if not isinstance(patterns, list) or not all(isinstance(p, str) for p in patterns):
            raise ValueError(f"Intent '{intent_name}' must have a list of string 'patterns'.")

        for pattern in patterns:
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ValueError(
                    f"Intent '{intent_name}' has invalid regex '{pattern}': {exc}"
                ) from exc

        responses = rule.get("responses")
        if (
            not isinstance(responses, list)
            or not responses
            or not all(isinstance(r, str) and r.strip() for r in responses)
        ):
            raise ValueError(
                f"Intent '{intent_name}' must have a non-empty list of non-empty string 'responses'."
            )

    return config


def load_intents_config(config_path: str | Path | None = None) -> dict[str, dict[str, Any]]:
    """Load and validate intent rules from a JSON file."""
    path = Path(config_path) if config_path is not None else DEFAULT_INTENTS_PATH
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return validate_intents_config(data)


class IntentMatcher:
    """Deterministic priority-ordered regex intent matcher."""

    def __init__(self, intents_config: dict[str, dict[str, Any]] | None = None) -> None:
        config = (
            validate_intents_config(intents_config)
            if intents_config is not None
            else load_intents_config()
        )
        self._config = config
        self._fallback_priority: int = config["fallback"]["priority"]

        compiled_rules = [
            _CompiledRule(
                intent=intent_name,
                priority=rule["priority"],
                patterns=tuple(re.compile(p) for p in rule["patterns"]),
            )
            for intent_name, rule in config.items()
            if intent_name != "fallback"
        ]
        # Highest priority first; break ties alphabetically for deterministic behavior.
        compiled_rules.sort(key=lambda item: (-item.priority, item.intent))
        self._rules: tuple[_CompiledRule, ...] = tuple(compiled_rules)

    def match(self, normalized_text: str) -> MatchResult:
        """Return the highest-priority intent whose pattern matches normalized_text."""
        if not normalized_text:
            return MatchResult(intent="fallback", priority=self._fallback_priority)

        for rule in self._rules:
            for pattern in rule.patterns:
                if pattern.search(normalized_text):
                    return MatchResult(
                        intent=rule.intent,
                        priority=rule.priority,
                        matched_pattern=pattern.pattern,
                    )

        return MatchResult(intent="fallback", priority=self._fallback_priority)
