from typing import Sequence

from django.db.models import Model
from django.http import HttpRequest, HttpResponse
from django.urls import include, path
from django.urls.resolvers import URLPattern, URLResolver
from rest_framework.decorators import permission_classes
from rest_framework.filters import FilterBackendProtocol
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.routers import DefaultRouter
from rest_framework.serializers import Serializer
from rest_framework.test import APIClient
from rest_framework.urlpatterns import format_suffix_patterns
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


def test_router_urls_are_url_patterns() -> None:
    """
    A router builds only URLPattern objects, so DRF's documented
    `urlpatterns += router.urls` and `urlpatterns = format_suffix_patterns(urlpatterns)`
    type check, and format_suffix_patterns hands back a resolver for each include it was given.
    """

    def view(request: HttpRequest) -> HttpResponse:
        return HttpResponse()

    router = DefaultRouter()

    assert_type(router.get_urls(), list[URLPattern])
    assert_type(router.urls, list[URLPattern])

    urlpatterns = [path("forgot-password/", view)]
    urlpatterns += router.urls
    urlpatterns = format_suffix_patterns(urlpatterns)
    assert_type(urlpatterns, list[URLPattern])

    with_include: list[URLPattern | URLResolver] = [path("api/", include(router.urls)), *router.urls]
    assert_type(format_suffix_patterns(with_include), list[URLPattern | URLResolver])
