from apps.category.models.category_model import Category
from apps.common.filters import GenericSearchFilter


# <<------------------------------------ Category Filter ------------------------------------->>
class CategoryFilter(GenericSearchFilter):
    """
    Filter for Category model
    """

    class Meta(GenericSearchFilter.Meta):
        model = Category
