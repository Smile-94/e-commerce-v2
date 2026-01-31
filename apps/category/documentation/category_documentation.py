from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)

from apps.category.serializers.category_serializer import CategorySerializer, CreateCategorySerializer
from apps.common.dataclass import ErrorResponse

TAG_NAME = "Category"


class CategoryDocumentation:
    @staticmethod
    def create():
        return extend_schema(
            tags=[TAG_NAME],
            summary="Create Category",
            description=(
                "Create a new category with validated fields.\n\n"
                "**Features:**\n"
                "- Validates request payload before creation\n"
                "- Ensures `name` and `slug` uniqueness\n"
                "- Returns minimal response with ID and success message\n"
                "- Defers cache creation until after DB commit\n\n"
                "**Request Fields:**\n"
                "- `name` (string, required)\n"
                "- `slug` (string, required)\n"
                "- Any other serializer-defined fields"
            ),
            request=CreateCategorySerializer,
            responses={
                201: OpenApiResponse(
                    response=None,
                    description="Category created successfully",
                    examples=[
                        OpenApiExample(
                            name="Success",
                            summary="Category created",
                            value={"status": 201, "message": "Created Category with id #1", "id": 1},
                            response_only=True,
                        ),
                    ],
                ),
                400: OpenApiResponse(
                    response=ErrorResponse,
                    description="Invalid request data or duplicate fields",
                    examples=[
                        OpenApiExample(
                            name="Validation Error",
                            summary="Request payload missing required fields",
                            value={
                                "status": 400,
                                "message": "Data Validation Error",
                                "errors": {"name": ["This field is required."]},
                            },
                            response_only=True,
                        ),
                        OpenApiExample(
                            name="Invalid Fields",
                            summary="Unexpected fields provided",
                            value={
                                "status": 400,
                                "message": "Invalid request fields",
                                "invalid_fields": ["invalid_field"],
                                "payload": {
                                    "name": "string",
                                    "slug": "string",
                                },
                            },
                            response_only=True,
                        ),
                        OpenApiExample(
                            name="Duplicate Name/Slug",
                            summary="Name or slug already exists",
                            value={
                                "status": 400,
                                "message": "Category with name 'Electronics' already exists",
                                "field": "name",
                                "info": "'Electronics' already exists",
                            },
                            response_only=True,
                        ),
                    ],
                ),
                500: OpenApiResponse(
                    response=ErrorResponse,
                    description="Internal server error",
                    examples=[
                        OpenApiExample(
                            name="Server Error",
                            summary="Unexpected server error",
                            value={
                                "status": 500,
                                "message": "Internal Server Error",
                            },
                            response_only=True,
                        ),
                    ],
                ),
            },
        )

    @staticmethod
    def retrieve():
        return extend_schema(
            tags=[TAG_NAME],
            summary="Retrieve Category",
            description=(
                "Retrieve a single category by its unique ID.\n\n"
                "**Features:**\n"
                "- Supports selective field response using `field_list`\n"
                "- Uses cache for faster responses when available\n"
                "- Falls back to database on cache miss\n\n"
                "**Field Selection:**\n"
                "- `field_list=*` → return all fields\n"
                "- `field_list=id,name,slug` → return only specified fields\n"
            ),
            parameters=[
                OpenApiParameter(
                    name="field_list",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    required=False,
                    description=(
                        "Comma-separated list of fields to include in the response.\n\n"
                        "Examples:\n"
                        "- `id,name,slug`\n"
                        "- `*` (return all fields)"
                    ),
                    examples=[
                        OpenApiExample(
                            name="Selected Fields",
                            value="id,name,slug",
                        ),
                        OpenApiExample(
                            name="All Fields",
                            value="*",
                        ),
                    ],
                ),
            ],
            responses={
                200: OpenApiResponse(
                    response=CategorySerializer,
                    description="Category retrieved successfully",
                    examples=[
                        OpenApiExample(
                            name="Success",
                            summary="Category retrieved",
                            value={
                                "status": 200,
                                "message": "Retrieved Category with id #1 from db",
                                "data": {
                                    "id": 1,
                                    "name": "Electronics",
                                    "slug": "electronics",
                                },
                            },
                            response_only=True,
                        ),
                    ],
                ),
                404: OpenApiResponse(
                    response=ErrorResponse,
                    description="Category not found",
                    examples=[
                        OpenApiExample(
                            name="Not Found",
                            summary="Invalid category ID",
                            value={
                                "status": 404,
                                "message": "Category not found with the ID: 99",
                            },
                            response_only=True,
                        ),
                    ],
                ),
                400: OpenApiResponse(
                    response=ErrorResponse,
                    description="Invalid field_list parameter",
                    examples=[
                        OpenApiExample(
                            name="Invalid Field",
                            summary="Unsupported field requested",
                            value={
                                "status": 400,
                                "message": "Bad Request",
                                "data": {"field_list": "Invalid fields: price"},
                            },
                            response_only=True,
                        ),
                    ],
                ),
                500: OpenApiResponse(
                    response=ErrorResponse,
                    description="Internal server error",
                    examples=[
                        OpenApiExample(
                            name="Server Error",
                            summary="Unexpected server error",
                            value={
                                "status": 500,
                                "message": "Internal Server Error",
                            },
                            response_only=True,
                        ),
                    ],
                ),
            },
        )
