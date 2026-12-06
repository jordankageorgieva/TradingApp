from django.contrib.auth import get_user_model
from django.db import models

from accounts.views import UserModel

# Create your models here.
UserModel = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=20)

    def __str__(self):
        return self.name

class Todo(models.Model):
    class StaeChoices(models.TextChoices):
        DONE = 'Done', 'Done'
        NOT_DONE = 'Not_Done', 'Not_Done'

    title = models.CharField(max_length=50)
    description = models.TextField()
    state = models.BooleanField(
        choices=((True, StaeChoices.DONE),
                 (False, StaeChoices.NOT_DONE)),
        default=False
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='todos'
    )
    assignees = models.ManyToManyField(
        to= UserModel,
        related_name='assigned_todos',
        blank=True,
    )

    def __str__(self):
        return self.title
