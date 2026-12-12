"""Response selection and dynamic template formatting."""

from collections.abc import Callable, Sequence
from datetime import datetime
import random
from typing import Any


class ResponseHandler:
    """Selects scripted responses and populates dynamic date/time placeholders."""

    def __init__(
        self,
        intents_config: dict[str, dict[str, Any]],
        now_fn: Callable[[], datetime] = datetime.now,
        chooser: Callable[[Sequence[str]], str] = random.choice,
    ) -> None:
        self._intents_config = intents_config
        self._now_fn = now_fn
        self._chooser = chooser
        self._dynamic_providers: dict[str, Callable[[], dict[str, str]]] = {
            "time": self._time_context,
            "date": self._date_context,
        }

    def _time_context(self) -> dict[str, str]:
        now = self._now_fn()
        formatted_time = now.strftime("%I:%M %p").lstrip("0")
        return {"time": formatted_time}

    def _date_context(self) -> dict[str, str]:
        now = self._now_fn()
        formatted_date = now.strftime("%A, %B %d, %Y").replace(" 0", " ")
        return {"date": formatted_date}

    def get_response(self, intent: str) -> tuple[str, str]:
        """Select a response for the given intent and apply dynamic values if needed."""
        if intent not in self._intents_config:
            raise KeyError(f"Unknown intent: '{intent}'")

        templates: list[str] = self._intents_config[intent]["responses"]
        selected = self._chooser(templates)

        provider = self._dynamic_providers.get(intent)
        if provider is not None:
            selected = selected.format(**provider())

        return selected, intent
