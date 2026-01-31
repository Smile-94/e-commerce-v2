from django.db import models
from django.utils.text import slugify

from apps.category.models.choices import CategoryTypeChoices
from apps.common.models import ActiveStatusChoices, BaseModel, SoftDeleteModel, TimeStampedModel, UserStampModel


# <<------------------------------------Product Category Model---------------------------------------->>
class Category(BaseModel, SoftDeleteModel, UserStampModel, TimeStampedModel):
    """
    Product Category Model
    """

    name = models.CharField(max_length=100, unique=True)
    icon = models.ImageField(upload_to="category_icons", null=True, blank=True)
    slug = models.SlugField(max_length=100, unique=True)
    CategoryType = models.CharField(max_length=20, choices=CategoryTypeChoices.choices, default=CategoryTypeChoices.OTHER.value)
    parent = models.ForeignKey("self", on_delete=models.CASCADE, related_name="category_children", null=True, blank=True)

    # SEO
    meta_title = models.CharField(max_length=160, null=True, blank=True)
    meta_description = models.TextField(null=True, blank=True)

    class Meta:
        app_label = "category"
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ("-pk",)
        db_table = "category"
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["name"]),
        ]

    def get_slug_name(self):
        base_slug = slugify(self.name)
        slug = base_slug
        counter = 1

        # Ensure slug uniqueness
        while Category.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def save(self, *args, **kwargs):
        """
        Auto-generate slug from name if not provided
        """
        if not self.slug and self.name:
            self.slug = self.get_slug_name()

        super().save(*args, **kwargs)

    def get_parent(self):
        if self.parent:
            return {
                "id": self.parent.id,
                "name": self.parent.name,
            }
        return None

    # ------------------------------------------------------------------
    # Category Tree Logic
    # ------------------------------------------------------------------
    def build_category_subtree(self):
        """
        Recursively build subtree starting from THIS category
        """
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "icon": self.icon.url if self.icon else None,
            "category_type": self.CategoryType,
            "children": [
                child.build_category_subtree()
                for child in self.category_children.filter(is_deleted=False, active_status=ActiveStatusChoices.ACTIVE.value)
            ],
        }

    def get_tree(self):
        """
        Public method to get category tree
        """
        return self.build_category_subtree()

    def __str__(self):
        return f"{self.name}({self.pk})"

    def __repr__(self):
        return f"<Category: {self.pk}-{self.name}>"
