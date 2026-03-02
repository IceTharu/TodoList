from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app import crud, models, schemas
from app.database import engine, get_db

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI()

# Setup templates
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, db: Session = Depends(get_db)):
    """Render the todo list template"""
    todos = crud.get_todos(db)
    return templates.TemplateResponse(
        "index.html", {"request": request, "todos": todos}
    )


@app.post("/add")
def add_todo(title: str = Form(...), db: Session = Depends(get_db)):
    """Add a new todo item"""
    if not title or title.strip() == "":
        raise HTTPException(status_code=400, detail="Title cannot be empty")

    todo_create = schemas.TodoCreate(title=title.strip(), completed=False)
    crud.create_todo(db, todo_create)
    return RedirectResponse(url="/", status_code=303)


@app.post("/complete/{todo_id}")
def complete_todo(todo_id: int, db: Session = Depends(get_db)):
    """Mark a todo as completed"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Toggle completed status
    todo_update = schemas.TodoCreate(
        title=db_todo.title, completed=not db_todo.completed
    )
    crud.update_todo(db, todo_id, todo_update)
    return RedirectResponse(url="/", status_code=303)


@app.post("/delete/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    """Delete a todo item"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    crud.delete_todo(db, todo_id)
    return RedirectResponse(url="/", status_code=303)
