from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from .models import Todo, TodoEvent, DeletedTodo
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.utils.timezone import now
from django.forms.models import model_to_dict
from django.utils.dateparse import parse_datetime




def todo_list(request):
    todos = Todo.objects.all().order_by('-created_at')

    total = todos.count()
    completed = todos.filter(completed=True).count()

    return render(
        request,
        'todos/todo_list.html',
        {
            'todos': todos,
            'total': total,
            'completed': completed
        }
    )





def create_todo(request):
    title = request.POST.get('title', '').strip()
    description = request.POST.get('description', '').strip()

    if not title:
        return HttpResponse("")

    todo = Todo.objects.create(title=title, description=description)
    TodoEvent.objects.create(todo=todo, event_type='CREATED')

    todo_html = render_to_string(
        "todos/partials/todo_item.html",
        {"todo": todo}
    )

    counter_html = render_counter_html()

    return HttpResponse(todo_html + counter_html)



def edit_todo(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)
    return render(request, "todos/partials/edit_form.html", {"todo": todo})


def update_todo(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)

    old_title = todo.title
    old_description = todo.description

    todo.title = request.POST.get("title")
    todo.description = request.POST.get("description")
    todo.save()

    TodoEvent.objects.create(
        todo=todo,
        event_type='UPDATED',
        details={
            "old_title": old_title,
            "new_title": todo.title,
            "old_description": old_description,
            "new_description": todo.description,
        }
    )

    todo_html = render_to_string(
        "todos/partials/todo_item.html",
        {"todo": todo}
    )

    counter_html = render_counter_html()

    return HttpResponse(todo_html + counter_html)


def toggle_todo(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)
    todo.completed = not todo.completed
    todo.save()

    TodoEvent.objects.create(
        todo=todo,
        event_type='CHECKED' if todo.completed else 'UNCHECKED'
    )

    todo_html = render_to_string(
        "todos/partials/todo_item.html",
        {"todo": todo}
    )

    counter_html = render_counter_html()

    return HttpResponse(todo_html + counter_html)



def delete_todo(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)

    # Convert history to JSON-safe format
    events = []
    for event in todo.events.order_by("timestamp"):
        events.append({
            "event_type": event.event_type,
            "timestamp": event.timestamp.isoformat(),  # ✅ FIX
            "details": event.details,
        })

    # Archive deleted todo
    DeletedTodo.objects.create(
        original_id=todo.id,
        title=todo.title,
        description=todo.description,
        completed=todo.completed,
        created_at=todo.created_at,
        updated_at=todo.updated_at,
        history=events,
    )

    # Delete original todo (history cascades)
    todo.delete()

    # Return ONLY counter update (OOB swap)
    return HttpResponse(render_counter_html())




def todo_history(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)
    events = todo.events.all().order_by('-timestamp')

    return render(
        request,
        "todos/partials/todo_history.html",
        {"events": events}
    )


def render_counter_html():
    total = Todo.objects.count()
    completed = Todo.objects.filter(completed=True).count()
    return render_to_string(
        "todos/partials/todo_counter.html",
        {"total": total, "completed": completed}
    )


def deleted_todos(request):
    deleted = DeletedTodo.objects.all().order_by("-deleted_at")
    return render(
        request,
        "todos/deleted_todos.html",
        {"deleted_todos": deleted}
    )


def restore_todo(request, deleted_id):
    deleted = get_object_or_404(DeletedTodo, id=deleted_id)

    # Restore Todo
    todo = Todo.objects.create(
        title=deleted.title,
        description=deleted.description,
        completed=deleted.completed,
        created_at=deleted.created_at,
        updated_at=deleted.updated_at,
    )

    # Restore history
    for event in deleted.history:
        TodoEvent.objects.create(
            todo=todo,
            event_type=event["event_type"],
            timestamp=parse_datetime(event["timestamp"]),
            details=event["details"],
        )

    # Add restore event
    TodoEvent.objects.create(todo=todo, event_type="RESTORED")

    deleted.delete()

    return redirect("todo_list")
