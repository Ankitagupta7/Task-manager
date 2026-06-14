# TaskFlow — Flask Task Manager

A full-stack task management web app built with Python & Flask.

## Features
- User Registration & Login (with password hashing)
- Session-based Authentication
- Add / Edit / Delete Tasks
- Mark Tasks as Complete
- Filter by All / Active / Done
- Priority levels (Low, Medium, High)
- Due date support
- Responsive dark-themed UI

## Tech Stack
| Layer      | Tech                      |
|------------|---------------------------|
| Backend    | Python, Flask             |
| Database   | SQLite + Flask-SQLAlchemy |
| Auth       | Flask Sessions, Werkzeug  |
| Frontend   | HTML, CSS (custom)        |

## Installation

```bash
# 1. Clone / open project folder
cd task-manager

# 2. Create virtual environment
python -m venv venv

# 3. Activate
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run
python app.py
```

Visit: http://127.0.0.1:5000

## Project Structure
```
task-manager/
├── app.py              # Main Flask app (routes + models)
├── requirements.txt
├── database.db         # Auto-created on first run
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── edit_task.html
└── static/
    └── style.css
```


