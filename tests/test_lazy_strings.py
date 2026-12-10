from typing import Any, NoReturn

from django.db.models import QuerySet
from django.utils.translation import gettext_lazy
from rest_framework import serializers
from rest_framework.exceptions import APIException, MethodNotAllowed, Throttled, ValidationError
from rest_framework.pagination import CursorPagination, PageNumberPagination
from rest_framework.request import Request
from rest_framework.validators import UniqueTogetherValidator, UniqueValidator
from rest_framework.versioning import URLPathVersioning
from rest_framework.views import APIView

# DRF's own messages are lazy translation strings, and DRF passes every message through
# force_str or str.format, so user code can set and pass lazy strings wherever DRF does.


def test_exceptions_accept_lazy_details() -> None:
    class ServiceUnavailable(APIException):
        default_detail = gettext_lazy("Service temporarily unavailable.")

    class SlowDown(Throttled):
        extra_detail_singular = gettext_lazy("Try again in {wait} second.")
        extra_detail_plural = gettext_lazy("Try again in {wait} seconds.")

    APIException(gettext_lazy("Something went wrong."))
    ValidationError(gettext_lazy("This field is invalid."), code="invalid")
    ValidationError({"name": [gettext_lazy("This field is required.")]})
    MethodNotAllowed("PATCH", detail=gettext_lazy("Not allowed."))
    ServiceUnavailable()
    SlowDown(wait=1)


def test_fields_accept_lazy_error_messages(queryset: QuerySet[Any]) -> None:
    class SlugField(serializers.CharField):
        default_error_messages = {"invalid": gettext_lazy("Enter a valid slug.")}  # noqa: RUF012 (written as in DRF)

    class BookSerializer(serializers.Serializer):
        title = serializers.CharField(error_messages={"blank": gettext_lazy("A title is required.")})
        author = serializers.PrimaryKeyRelatedField(
            queryset=queryset,
            error_messages={"does_not_exist": gettext_lazy("Unknown author.")},
        )

    SlugField()
    BookSerializer()


def test_validators_accept_lazy_messages(queryset: QuerySet[Any]) -> None:
    class UniqueSlug(UniqueValidator):
        message = gettext_lazy("This slug is taken.")

    UniqueValidator(queryset, message=gettext_lazy("This title is taken."))
    UniqueTogetherValidator(queryset, ["title", "author"], message=gettext_lazy("Already exists."))
    UniqueSlug(queryset)


def test_pagination_and_versioning_accept_lazy_messages() -> None:
    class Pages(PageNumberPagination):
        invalid_page_message = gettext_lazy("No such page.")

    class Cursors(CursorPagination):
        invalid_cursor_message = gettext_lazy("No such cursor.")

    class Versions(URLPathVersioning):
        invalid_version_message = gettext_lazy("No such version.")

    Pages()
    Cursors()
    Versions()


def test_permission_denied_accepts_lazy_message() -> None:
    class ReadOnlyView(APIView):
        def deny(self, request: Request) -> NoReturn:
            self.permission_denied(request, message=gettext_lazy("This view is read-only."))

    ReadOnlyView()


def test_reading_messages_works_like_str() -> None:
    field = serializers.CharField()

    APIException.default_detail.format()
    field.error_messages["blank"].format()
    UniqueValidator.message.upper()
