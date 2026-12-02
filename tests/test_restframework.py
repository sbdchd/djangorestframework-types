from typing import Any, Sequence

from django.db.models import Model
from rest_framework.decorators import permission_classes
from rest_framework.fields import CharField, Field
from rest_framework.filters import FilterBackendProtocol
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.serializers import Serializer
from rest_framework.test import APIClient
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


def test_serializer_get_fields_override_can_name_a_bare_field() -> None:
    """
    The fields of a serializer are not one field type,
    so an override that annotates them names Field without arguments.
    """

    class FieldsSerializer(Serializer):
        def get_fields(self) -> dict[str, Field]:
            fields = super().get_fields()
            fields["extra"] = CharField()
            return fields

    assert_type(FieldsSerializer().get_fields(), dict[str, Field[Any, Any, Any, Any]])
