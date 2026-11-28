# Todo List

A Django application for managing tasks and tags.

## Features

- Create, update and delete tasks and tags.
- Mark tasks as completed or undo completion.
- Set optional deadlines and assign multiple tags.
- Show incomplete tasks first and newest tasks first.
- Sort tags alphabetically.
- Display 10 tasks or tags per page.

## Setup

Requires Python 3.13+ and uv.

```bash
git clone https://github.com/20jofi00/Todo-list.git
cd Todo-list
git checkout dev
uv sync
```

Copy `.env.example` to `.env` and fill in `DJANGO_SECRET_KEY`.
Generate a key with:

```bash
uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Apply migrations and start the server:

```bash
uv run python manage.py migrate
uv run python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Tests

```bash
uv run python manage.py test
```
