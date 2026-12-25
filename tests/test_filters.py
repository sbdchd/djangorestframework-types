from typing import Optional, Sequence

from django.db.models import Model, QuerySet
from rest_framework.filters import SearchFilter
from rest_framework.request import Request
from rest_framework.views import APIView
from typing_extensions import assert_type


def test_search_filter_types(view: APIView, request: Request, queryset: QuerySet[Model]) -> None:
    search_filter = SearchFilter()

    assert_type(search_filter.get_search_fields(view, request), Optional[Sequence[str]])
    search_filter.must_call_distinct(queryset, ["title", "^author__name"])
    search_filter.must_call_distinct(queryset, None)  # type: ignore[arg-type]
