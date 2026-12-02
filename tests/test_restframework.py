from typing import Sequence

from django.db.models import Model
from rest_framework.decorators import permission_classes
from rest_framework.filters import FilterBackendProtocol
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.serializers import Serializer
from rest_framework.test import APIClient, APIRequestFactory
from typing_extensions import assert_type


def test_test_client_types() -> None:
    client = APIClient()

    res = client.get("/api/v1/foo")

    assert_type(res.status_code, int)


def test_decorator_types() -> None:
    permission_classes([IsAuthenticated])
    permission_classes([IsAuthenticated | IsAdminUser])


def test_filter_backends_types() -> None:
    """
    django-filter does not use typing, so we're testing if untyped code also works fine
    with our types.

    https://github.com/carltongibson/django-filter/pull/1585
    """

    class DjangoFilterBackend:
        def filter_queryset(self, request, queryset, view):  # type: ignore
            filterset = self.get_filterset(request, queryset, view)  # type: ignore
            return filterset.qs

    class BookModel(Model):
        pass

    class BookAPIView(GenericAPIView[BookModel]):
        filter_backends = (DjangoFilterBackend,)

    class EmptySerializer(Serializer):
        pass

    class UnspecifiedAPIView(GenericAPIView):
        serializer_class = EmptySerializer

    # mypy and pyright works differently here:
    # mypy: Expression is of type "tuple[type[DjangoFilterBackend]]", not "Sequence[type[FilterBackendProtocol]]"  [assert-type]
    # Disable this check for now in mypy.
    # At least assigning to filter_backends works fine, that's our main concern here.
    assert_type(BookAPIView.filter_backends, Sequence[type[FilterBackendProtocol]])  # type: ignore[assert-type]
    assert_type(UnspecifiedAPIView.serializer_class, type[EmptySerializer])


def test_test_client_takes_headers_and_query_params() -> None:
    """DRF's test client forwards headers and query_params to Django's, which has taken both since 4.2 and 5.1."""
    client = APIClient()
    headers = {"Referer": "https://example.com"}
    query_params = {"tag": ["a", "b"], "page": "2"}

    client.get("/api/v1/foo", headers=headers, query_params=query_params)
    client.post("/api/v1/foo", {"a": 1}, format="json", headers=headers, query_params=query_params)
    client.put("/api/v1/foo", {"a": 1}, format="json", headers=headers, query_params=query_params)
    client.patch("/api/v1/foo", {"a": 1}, format="json", headers=headers, query_params=query_params)
    client.delete("/api/v1/foo", headers=headers, query_params=query_params)
    client.options("/api/v1/foo", headers=headers, query_params=query_params)

    factory = APIRequestFactory()
    factory.get("/api/v1/foo", headers=headers, query_params=query_params)
    factory.post("/api/v1/foo", {"a": 1}, format="json", headers=headers, query_params=query_params)
    factory.generic("GET", "/api/v1/foo", headers=headers, query_params=query_params)
