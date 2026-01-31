from rest_framework import serializers

from apps.category.models.category_model import Category
from apps.category.models.choices import CategoryTypeChoices
from apps.common.generic_mixin.serializer_mixin import FilterFieldMixin


# <<------------------------------------Category Serializer---------------------------------------->>
class CreateCategorySerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    slug = serializers.SlugField(max_length=100, required=False)
    icon = serializers.ImageField(required=False)
    CategoryType = serializers.ChoiceField(choices=CategoryTypeChoices.choices)
    parent = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), required=False)
    meta_title = serializers.CharField(max_length=160, required=False)
    description = serializers.CharField(required=False)
    meta_description = serializers.CharField(required=False)


# <<------------------------------------Category Serializer---------------------------------------->>
class CategorySerializer(FilterFieldMixin, serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=100, read_only=True)
    slug = serializers.SlugField(max_length=100, required=False, read_only=True)
    icon = serializers.ImageField(required=False, allow_null=True, read_only=True)
    CategoryType = serializers.ChoiceField(choices=CategoryTypeChoices.choices, read_only=True)
    parent = serializers.SerializerMethodField(read_only=True)
    children = serializers.SerializerMethodField(read_only=True, allow_null=True)
    meta_title = serializers.CharField(max_length=160, required=False, read_only=True)
    description = serializers.CharField(required=False, read_only=True)
    meta_description = serializers.CharField(required=False, read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    def get_parent(self, obj):
        return obj.get_parent()

    def get_children(self, obj):
        return obj.get_tree()
