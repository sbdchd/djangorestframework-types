from typing import Sequence

from django.db.models import Model
from rest_framework.decorators import permission_classes
from rest_framework.fields import CharField, ChoiceField, DecimalField, DurationField, FileField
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


def test_field_constructor_types() -> None:
    # Field.__new__ returns an instance of the class it is called on, and __deepcopy__ rebuilds that class.
    assert_type(ChoiceField(choices=[("a", "A")]), ChoiceField)
    assert_type(CharField(max_length=3).__deepcopy__({}), CharField)
    # With the class known, each field's __init__ is checked, so it takes what DRF takes.
    assert_type(ChoiceField(choices=[("a", "A")], allow_null=True, default=None), ChoiceField)
    assert_type(FileField(allow_null=True, default=None), FileField)
    assert_type(DecimalField(max_digits=5, decimal_places=2, normalize_output=True), DecimalField)
    assert_type(DurationField(format="iso-8601"), DurationField)
