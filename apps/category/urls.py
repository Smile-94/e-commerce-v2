from django.urls import path

from apps.category.views.category_view import CreateCategoryAPIView, ListCategoryAPIView, RetrieveCategoryAPIView

urlpatterns = [
    path("create/", CreateCategoryAPIView.as_view(), name="create-category"),
    path("details/<int:pk>/", RetrieveCategoryAPIView.as_view(), name="retrieve-category"),
    path("list/", ListCategoryAPIView.as_view(), name="list-category"),
]
