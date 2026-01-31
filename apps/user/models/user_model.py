from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import SoftDeleteModel, TimeStampedModel
from apps.user.models.choices import UserSourceChoices
from apps.user.models.role_model import Role


# <<------------------------------------User Model Manager---------------------------------------->>
class UserManager(BaseUserManager):
    def create_superuser(self, username, email, password, **extra_fields):
        if not username or not email or not password:
            raise ValueError(_("You must provide valid username, email and password"))

        user = self.model(username=username, email=email, password=password, is_superuser=True, is_staff=True)
        user.set_password(password)
        user.save()
        return user

    def create_user(self, username, email, password, **extra_fields):
        if not username:
            raise ValueError(_("You must provide a username"))

        if not email:
            raise ValueError(_("You must provide a email"))

        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.full_clean()
        user.save()
        return user


# <<------------------------------------User Model---------------------------------------->>ssss
class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel, SoftDeleteModel):
    username = models.CharField(max_length=100, unique=True, null=True, blank=True, validators=[UnicodeUsernameValidator()])
    email = models.EmailField(_("email address"), unique=True, null=True, blank=True)
    phone = models.CharField(max_length=100, unique=True, null=True, blank=True)
    role = models.ForeignKey(Role, blank=True, null=True, on_delete=models.SET_NULL, related_name="user_role")
    source = models.CharField(max_length=20, choices=UserSourceChoices.choices, default=UserSourceChoices.APP.value)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    objects = UserManager()

    class Meta:
        db_table = "user"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def get_user_rbac_permissions(self):
        return self.role.permissions.all().prefetch_related("permissions")

    def get_short_name(self):
        return self.username

    def __str__(self):
        return f"{self.username}"

    def __repr__(self):
        return f"<User: {self.username}, {self.pk}>"
