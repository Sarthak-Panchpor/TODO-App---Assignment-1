from django.urls import path
from . import views

urlpatterns = [
    path("", views.todo_list, name="todo_list"),
    path("create/", views.create_todo, name="create_todo"),
    path("edit/<int:todo_id>/", views.edit_todo, name="edit_todo"),
    path("update/<int:todo_id>/", views.update_todo, name="update_todo"),
    path("toggle/<int:todo_id>/", views.toggle_todo, name="toggle_todo"),
    path("delete/<int:todo_id>/", views.delete_todo, name="delete_todo"),
    path("history/<int:todo_id>/", views.todo_history, name="todo_history"),
    path("deleted/", views.deleted_todos, name="deleted_todos"),
    path("restore/<int:deleted_id>/", views.restore_todo, name="restore_todo"),

]
