from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


class Role(models.TextChoices):
    HOMEOWNER = "homeowner"
    INSTALLER = "installer"


class UserManager(BaseUserManager["User"]):
    def create_user(self, email, password, **fields):
        user = self.model(email=email.lower(), **fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    company_name = models.CharField(max_length=150, blank=True, default="")
    role = models.CharField(max_length=20, choices=Role.choices)

    USERNAME_FIELD = "email"

    objects = UserManager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(role__in=Role.values),
                name="user_role_valid",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(role=Role.HOMEOWNER, company_name="")
                    | (models.Q(role=Role.INSTALLER) & ~models.Q(company_name=""))
                ),
                name="user_company_name_matches_role",
            ),
        ]

    def __str__(self):
        return self.email
