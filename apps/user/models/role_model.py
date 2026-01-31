from django.db import models

from apps.common.models import BaseModel, TimeStampedModel, UserStampModel
from apps.user.models.rbac_permission_model import RBACPermission


# <<------------------------------------Role Model Manager---------------------------------------->>
class RoleManager(models.Manager):
    def get_all_role(self):
        return self.all()

    def get_all_active_role(self):
        return self.filter(is_active=True)


# <<------------------------------------Role Model---------------------------------------->>
class Role(BaseModel, TimeStampedModel, UserStampModel):
    name = models.CharField(max_length=100, null=False, blank=False)
    description = models.TextField(null=True, blank=True)
    permissions = models.ManyToManyField(RBACPermission, blank=True, related_name="roles_permissions")

    objects = RoleManager()

    class Meta:
        verbose_name = "Role"
        verbose_name_plural = "Roles"
        db_table = "role"

    def __str__(self):
        return self.name
