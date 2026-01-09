from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Todo, TodoEvent

admin.site.register(Todo)
admin.site.register(TodoEvent)
