import logging

from django.db.models import Q
from django.db.transaction import atomic, on_commit
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.views import APIView

from _library.functions.allowed_method import allowed_methods
from _library.functions.paginator import get_paginate_and_serialized_data
from apps.category.documentation.category_documentation import CategoryDocumentation
from apps.category.filters.category_filter import CategoryFilter
from apps.category.models.category_model import Category
from apps.category.serializers.category_serializer import CategorySerializer, CreateCategorySerializer
from apps.category.tasks.category_tasks import create_category_cache
from apps.common.error_codes import BAD_REQUEST_DEVELOPER_ERROR, BAD_REQUEST_USER_ERROR, INTERNAL_SERVER_ERROR
from apps.common.filters import build_and_filter
from apps.common.functions.celery_helpers import safe_delay
from apps.common.functions.create_instance import create_instance
from apps.common.functions.formatters import response_formatter
from apps.common.functions.parse_field_list import get_field_list_from_request, get_supported_field_list_string
from apps.common.functions.payload_generator import get_payload_data
from apps.common.functions.validators import validate_field_list, validate_query_params, validate_request_fields
from apps.common.services.cache_services import get_cache_data
from apps.common.success_codes import SUCCESS_RESPONSE_200, SUCCESS_RESPONSE_201

logger = logging.getLogger(__name__)


# <<------------------------------------ Create Category View---------------------------------------->>
@allowed_methods("POST")
class CreateCategoryAPIView(APIView):
    """
    Create a new Category
    """

    model_class = Category
    serializer_class = CreateCategorySerializer

    def __init__(self, **kwargs):
        self.queryset = None
        super().__init__(**kwargs)

    @CategoryDocumentation.create()
    def post(self, request):
        """
        Create a new Category
        - Validate request fields
        - Create new Category instance
        - Return success response
        """
        try:
            if not request.data:
                data = {"message": "No request data provided", "payload": get_payload_data(self.serializer_class)}
                return response_formatter(BAD_REQUEST_DEVELOPER_ERROR, data)

            invalid_fields = validate_request_fields(
                model_class=self.model_class, request_data=request.data, serializer_class=self.serializer_class
            )
            if invalid_fields:
                data = {
                    "message": "Invalid request fields",
                    "invalid_fields": invalid_fields,
                    "payload": get_payload_data(self.serializer_class),
                }
                return response_formatter(BAD_REQUEST_DEVELOPER_ERROR, data)

            # Initialize serializer with request data (no DB access yet)
            serializer = self.serializer_class(data=request.data)

            # Validate incoming data before any database interaction
            if not serializer.is_valid():
                data = {"errors": serializer.errors, "message": "Data Validation Error"}
                return response_formatter(BAD_REQUEST_USER_ERROR, data)

            # Extract validated fields for uniqueness check
            category_name = serializer.validated_data.get("name")
            category_slug = serializer.validated_data.get("slug")

            # Single optimized query to prevent duplicate name/code entries
            # values() limits payload size and avoids full model hydration
            existing = (
                self.model_class.objects.filter(Q(name=category_name) | Q(slug=category_slug)).values("name", "slug").first()
            )

            # Fail fast if uniqueness constraint is violated
            if existing:
                field = "name" if existing["name"] == category_name else "slug"
                value = category_name if field == "name" else category_slug

                data = {
                    "field": field,
                    "info": f"'{value}' already exists",
                    "message": f"{self.model_class.__name__} with {field} '{value}' already exists",
                }
                return response_formatter(BAD_REQUEST_USER_ERROR, data)

            # Atomic transaction ensures DB consistency in concurrent environments
            with atomic():
                # Centralized instance creation to enforce uniform creation logic
                self.queryset = create_instance(self.model_class, serializer.validated_data)

                # Defer cache creation until AFTER successful DB commit
                # Prevents stale cache if transaction rolls back
                on_commit(lambda: safe_delay(create_category_cache, self.queryset.id if self.queryset else None))

                # Minimal response payload to reduce response size
                data = {"id": self.queryset.id, "message": f"Created {self.model_class.__name__} with id #{self.queryset.id}"}
                return response_formatter(SUCCESS_RESPONSE_201, data)

        except Exception as e:
            logger.exception(f"ERROR:------------>> CreateCategoryView Error {e}")
            return response_formatter(INTERNAL_SERVER_ERROR)


# <<------------------------------------ List Category View---------------------------------------->>
@allowed_methods("GET")
class ListCategoryAPIView(APIView):
    """
    List all Categories

    - Supports selective field response via `field_list`
    - Supports basic filtering via `query` param (search in name)
    - Supports pagination with `limit` and `offset`
    """

    model_class = Category
    serializer_class = CategorySerializer
    pagination_class = LimitOffsetPagination
    filter_class = CategoryFilter
    search_fields = ["id__exact", "name__istartswith"]
    query_filter = {"active_status": "active_status__exact", "category_type": "CategoryType__exact"}

    def __init__(self, **kwargs):
        self.queryset = None
        self.field_list = "*"
        super().__init__(**kwargs)

    def get(self, request):
        try:
            # Validate query params
            valid_params, invalid_params = validate_query_params(request, self.query_filter, query_type="list")
            if invalid_params:
                data = {"message": "Invalid query params", "invalid_params": invalid_params, "supported_params": valid_params}

                return response_formatter(BAD_REQUEST_DEVELOPER_ERROR, data)
            # Extract and validate requested fields
            self.field_list = get_field_list_from_request(request)
            invalid_fields = validate_field_list(
                field_list=self.field_list, serializer_class=self.serializer_class, model_class=self.model_class
            )
            if invalid_fields:
                return response_formatter(
                    BAD_REQUEST_DEVELOPER_ERROR,
                    {
                        "message": "Invalid field_list in field_list parameter",
                        "invalid_fields": invalid_fields,
                        "supported_fields": get_supported_field_list_string(self.serializer_class),
                    },
                )

            # Base queryset
            filtered_query = self.model_class.objects.filter(
                build_and_filter(self.query_filter, request.query_params)
            ).select_related("parent")
            self.queryset = self.filter_class(request.GET, queryset=filtered_query, search_fields=self.search_fields).qs

            data = get_paginate_and_serialized_data(self.serializer_class, self.queryset, request, field_list=self.field_list)

            response = {"message": "Retrieved Category List", "results": data}

            return response_formatter(SUCCESS_RESPONSE_200, response)

        except Exception as e:
            logger.exception(f"ERROR:------------>> ListCategoryAPIView Error {e}")
            return response_formatter(INTERNAL_SERVER_ERROR)


# <<------------------------------------ Retrieve Category View---------------------------------------->>
@allowed_methods("GET")
class RetrieveCategoryAPIView(APIView):
    """
    Retrieve a single Category
    """

    model_class = Category
    serializer_class = CategorySerializer

    def __init__(self, **kwargs):
        self.queryset = None
        self.field_list = "*"
        super().__init__(**kwargs)

    @CategoryDocumentation.retrieve()
    def get(self, request, pk):
        try:
            # Fields to be returned in response (GraphQL-like selection)
            # Can later be moved to query params: ?field_list=id,name,slug
            self.field_list = get_field_list_from_request(request)

            # Validate field_list against serializer/model fields
            invalid_fields = validate_field_list(
                field_list=self.field_list, serializer_class=self.serializer_class, model_class=self.model_class
            )
            if invalid_fields:
                data = {
                    "message": "Invalid field_list in field_list parameter",
                    "invalid_fields": invalid_fields,
                    "supported_fields": get_supported_field_list_string(self.serializer_class),
                }
                return response_formatter(BAD_REQUEST_DEVELOPER_ERROR, data)

            # ---------------- CACHE LOOKUP ----------------
            # Try fetching serialized data from cache first
            response_data = get_cache_data(model=self.model_class, instance_id=pk, field_list=self.field_list)

            if response_data:
                # Cache hit: enrich response with context message
                response_data["message"] = f"Retrieved {self.model_class.__name__} with id #{pk} from cache"
                return response_formatter(SUCCESS_RESPONSE_200, response_data)

            # ---------------- DATABASE QUERY ----------------
            # Cache miss: fetch from database
            # select_related is used to avoid extra queries for parent
            self.queryset = self.model_class.objects.filter(pk=pk).select_related("parent").first()

            if not self.queryset:
                # Graceful handling for non-existent resource
                data = {"message": f"Category not found with the ID: {pk}"}
                return response_formatter(BAD_REQUEST_USER_ERROR, data)

            # ---------------- SERIALIZATION ----------------
            # Serialize only requested fields using FieldList wrapper
            response_data = self.serializer_class(self.queryset, context={"field_list": self.field_list}).data

            # Add context message to response
            response_data["message"] = f"Retrieved {self.model_class.__name__} with id #{pk} from db"

            # ---------------- ASYNC CACHE POPULATION ----------------
            # Cache write is deferred to background task to avoid blocking response
            safe_delay(create_category_cache, self.queryset.id)

            return response_formatter(SUCCESS_RESPONSE_200, response_data)

        except Exception as e:
            logger.exception(f"ERROR:------------>> RetrieveCategoryView Error {e}")
            return response_formatter(INTERNAL_SERVER_ERROR)
