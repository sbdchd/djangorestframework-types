from collections.abc import Sequence
from re import Pattern
from typing import TypeVar

from django.urls.resolvers import URLPattern, URLResolver

_P = TypeVar("_P", bound=URLPattern | URLResolver)

def apply_suffix_patterns(
    urlpatterns: Sequence[_P],
    suffix_pattern: str | Pattern[str],
    suffix_required: bool,
    suffix_route: str | None = ...,
) -> list[_P]: ...
def format_suffix_patterns(
    urlpatterns: Sequence[_P],
    suffix_required: bool = ...,
    allowed: list[URLPattern | Pattern[str] | str] | None = ...,
) -> list[_P]: ...
