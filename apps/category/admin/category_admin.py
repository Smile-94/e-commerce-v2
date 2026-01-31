from django.contrib import admin
from rangefilter.filters import DateTimeRangeFilterBuilder

from apps.category.models.category_model import Category


# <<------------------------------------Category Admin---------------------------------------->>
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("pk", "name", "slug", "icon", "CategoryType", "parent", "active_status", "created_at", "updated_at")
    list_filter = (
        "active_status",
        "is_deleted",
        ("created_at", DateTimeRangeFilterBuilder()),
        ("updated_at", DateTimeRangeFilterBuilder()),
    )
    search_fields = ("pk", "name", "slug", "icon", "CategoryType", "parent")
    ordering = ("-pk",)
    list_per_page = 20
