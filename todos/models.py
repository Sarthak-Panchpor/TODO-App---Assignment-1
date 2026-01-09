from django.db import models


class Todo(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class TodoEvent(models.Model):
    EVENT_CHOICES = [
        ('CREATED', 'Created'),
        ('UPDATED', 'Updated'),
        ('CHECKED', 'Checked'),
        ('UNCHECKED', 'Unchecked'),
        ('DELETED', 'Deleted'),
    ]

    todo = models.ForeignKey(Todo, on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=20, choices=EVENT_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(blank=True, null=True)


class DeletedTodo(models.Model):
    original_id = models.IntegerField()
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    completed = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    deleted_at = models.DateTimeField(auto_now_add=True)
    history = models.JSONField()


    def __str__(self):
        return f"Deleted: {self.title}"
