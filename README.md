# Todo List

A Django application for managing tasks and tags.

## Features

- Create, edit and delete tasks and tags.
- Mark tasks as completed or incomplete.
- Add deadlines and assign tags to tasks.

## Stack

Python 3.13+, Django, SQLite, Bootstrap 5, django-crispy-forms.

## Run locally

Install dependencies using uv:

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

Open http://127.0.0.1:8000/.
