# Momentum

A procrastination-aware task manager. Momentum breaks big goals into milestones and concrete actions, then tells you which single action to work on next.

> **Status: in active development.** Accounts, the data model and the goal → milestone → action planning flow work. Urgency scoring, the home view, streaks and deployment are next (see [Roadmap](#roadmap)).

<!-- Add screenshots here once the home view and detail pages are built. -->

## Why I built it

I kept setting big goals and then never starting them. The goal was too vague to know what to do first, deadlines didn't feel real until they were close, and every planner I tried I stopped using after a few weeks. Momentum is built around those three problems:

1. **No clear first step.** Every goal has to be broken down into milestones, and every milestone into actions small enough to do in one sitting.
2. **Deadlines that feel abstract.** Each action gets an urgency score from its deadline, estimated effort and the importance of its goal, so the most urgent thing shows up before it turns into a crisis.
3. **Systems that get abandoned.** A quick-capture box (add a task in seconds, sort it later) and a 14-day streak make it easy to come back.

The home page is meant to show just one thing: the most urgent action you can take right now.

## Features

**Working now**
- Accounts: register, log in, log out, and change password (old password required). Passwords are hashed with Werkzeug, and all forms are CSRF-protected through Flask-WTF.
- Planning flow: create a goal, add milestones to it, then add actions to each milestone.
- Date rules across levels: a milestone can't be due after its goal, and an action can't be due after its milestone.
- Time estimates: a milestone's estimated hours are calculated from its actions.
- View All page listing your goals, sorted by due date.

**In progress**
- Detail, edit and delete pages for goals, milestones and actions. The route logic is written, including removing a goal's milestones and actions when it's deleted and recalculating hours when an action changes. The templates are being built.
- Ownership checks on the detail, edit and delete routes, so an item can only be opened by the user who owns it

**Planned**
- Mark actions complete; milestones and goals complete automatically when all their children are done
- Urgency scoring, with a home page that shows the most urgent action and a short queue of what comes next
- 14-day completion streak
- Quick-capture input and a triage queue for sorting captured tasks later
- Deployment to Render or Railway with PostgreSQL

## Tech stack

| Area | Tools |
|---|---|
| Backend | Python, Flask (application factory, Blueprints) |
| Database | SQLAlchemy via Flask-SQLAlchemy, Alembic migrations via Flask-Migrate, SQLite (development), PostgreSQL (planned for production) |
| Auth and forms | Flask-Login, Flask-WTF / WTForms, Werkzeug password hashing |
| Frontend | Jinja2 templates, HTML, CSS |

## Data model

Each user owns goals, each goal is broken into milestones, and each milestone into actions.

```mermaid
erDiagram
    USER ||--o{ GOAL : owns
    GOAL ||--o{ MILESTONE : "breaks into"
    MILESTONE ||--o{ ACTION : "breaks into"

    USER {
        int id PK
        string username
        string email UK
        string password "hashed"
        datetime created_at
    }
    GOAL {
        int id PK
        int owner FK
        string content
        date due_date
        int importance "1-10"
        datetime completed_at "null until done"
    }
    MILESTONE {
        int id PK
        int goal_id FK
        string content
        date due_date
        int importance "1-10"
        float estimated_hour "sum of its actions"
        datetime completed_at "null until done"
    }
    ACTION {
        int id PK
        int milestone_id FK
        string content
        date due_date
        float estimated_hour
        datetime completed_at "null until done"
    }
```

## Design decisions

- **`completed_at` is a timestamp, not a true/false flag.** One column records both whether something is done and when, which is what the streak tracker needs.
- **Rules between levels are enforced in the app, not the database.** SQLite can't easily express "a child's due date must be on or before its parent's", so the routes check it before saving.
- **A multi-page add flow instead of one dynamic form.** This keeps all the logic in Flask. A single-page version would need JavaScript to add form rows on the fly, which is a possible later improvement.
- **Separate view/edit/delete routes for each model.** A plain GET request has no form data to say whether it's for a goal, milestone or action, so each type gets its own route.
- **Children are deleted explicitly before their parent.** Deleting a goal walks through its milestones and actions in the route rather than relying on ORM cascade settings. That's simple at this size, and cascades remain an option later.
- **Commit order matters for calculated values.** When an action is deleted, the delete is committed before the milestone's hours are recalculated, so the deleted action isn't counted.
- **Application factory with one Blueprint.** Routes register on a Blueprint that the app picks up in `create_app()`, which avoids circular imports between the app and its routes.
- **Post/Redirect/Get** after every successful form submission, so refreshing the page doesn't resubmit the form.

## Getting started

You need Python 3.10 or newer and Git.

```bash
git clone https://github.com/wenfanZ/momentum.git
cd momentum
python -m venv venv
```

Activate the virtual environment:

- Windows (PowerShell): `venv\Scripts\activate`
- macOS / Linux: `source venv/bin/activate`

Then install the dependencies, build the database and start the server:

```bash
pip install -r requirements.txt
flask db upgrade      # creates instance/momentum.db with all tables
python run.py
```

Open http://127.0.0.1:5000 and register an account.

> On Windows, if `python`, `pip` or `flask` isn't recognized, use the `py` launcher: `py -m venv venv`, `py -m pip install -r requirements.txt`, `py -m flask db upgrade`, `py run.py`.

## Project structure

```
momentum/
├── app/
│   ├── __init__.py        # create_app(): config, database, migrations, login manager
│   ├── models.py          # User, Goal, Milestone, Action
│   ├── routes.py          # all routes, on the "main" Blueprint
│   ├── forms.py           # Flask-WTF form classes
│   ├── static/
│   │   └── style.css
│   └── templates/         # Jinja2 templates, all extending base.html
├── migrations/            # Alembic migration scripts
├── requirements.txt
└── run.py                 # entry point
```

## Roadmap

1. Finish the detail/edit pages and add ownership checks to every item route
2. Mark-complete for actions, with completion rolling up to milestones and goals
3. Urgency scoring and the "next action" home page
4. Move the secret key and database URL into environment variables, switch to PostgreSQL, and deploy
5. Streak tracker, then quick-capture and triage

## What I learned

<!-- DRAFT: rewrite in your own words, and keep only what you'd be comfortable explaining in an interview. -->
- How to design a relational schema with chained one-to-many relationships, and how foreign keys and SQLAlchemy relationships map onto it
- How to manage schema changes with migrations, including fixing a SQLite migration that failed because its constraints had no names
- Why the order of database commits matters when one value is calculated from other rows
- How to structure a Flask app with an application factory and Blueprints to avoid circular imports

---

Built by Wenfan Zhong, University of Washington.