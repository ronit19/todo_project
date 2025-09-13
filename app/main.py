import logging
import sqlite3
from fastapi import FastAPI, HTTPException, Depends, Request, Form
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_201_CREATED
from . import db, schemas
from typing import List

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

# init DB
db.init_db()

app = FastAPI(title='To-Do List API (raw SQL)')
templates = Jinja2Templates(directory='app/templates')

def row_to_task(row: sqlite3.Row) -> dict:
    return {
        'id': row['id'],
        'title': row['title'],
        'description': row['description'],
        'due_date': row['due_date'],
        'status': row['status']
    }

@app.post('/api/tasks', status_code=HTTP_201_CREATED, response_model=schemas.TaskInDB)
def create_task(task: schemas.TaskCreate):
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO tasks (title, description, due_date, status) VALUES (?, ?, ?, ?)',
                (task.title, task.description, task.due_date, task.status))
    conn.commit()
    task_id = cur.lastrowid
    cur.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cur.fetchone()
    conn.close()
    logger.info('Created task id=%s title=%s', task_id, task.title)
    return row_to_task(row)

@app.get('/api/tasks', response_model=List[schemas.TaskInDB])
def list_tasks():
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM tasks ORDER BY id DESC')
    rows = cur.fetchall()
    conn.close()
    return [row_to_task(r) for r in rows]

@app.get('/api/tasks/{task_id}', response_model=schemas.TaskInDB)
def get_task(task_id: int):
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail='Task not found')
    return row_to_task(row)

@app.put('/api/tasks/{task_id}', response_model=schemas.TaskInDB)
def update_task(task_id: int, task_in: schemas.TaskUpdate):
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail='Task not found')
    updates = []
    params = []
    for k, v in task_in.dict(exclude_unset=True).items():
        updates.append(f"{k} = ?")
        params.append(v)
    if updates:
        params.append(task_id)
        sql = 'UPDATE tasks SET ' + ', '.join(updates) + ' WHERE id = ?'
        cur.execute(sql, tuple(params))
        conn.commit()
    cur.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    updated = cur.fetchone()
    conn.close()
    logger.info('Updated task id=%s', task_id)
    return row_to_task(updated)

@app.delete('/api/tasks/{task_id}', response_model=dict)
def delete_task(task_id: int):
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail='Task not found')
    cur.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    logger.info('Deleted task id=%s', task_id)
    return {'ok': True}

@app.get('/', response_class=RedirectResponse)
def root():
    return RedirectResponse(url='/tasks')

@app.get('/tasks')
def tasks_page(request: Request):
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM tasks ORDER BY id DESC')
    rows = cur.fetchall()
    conn.close()
    tasks = [row_to_task(r) for r in rows]
    return templates.TemplateResponse('index.html', {'request': request, 'tasks': tasks})

@app.get('/add')
def add_page(request: Request):
    return templates.TemplateResponse('add.html', {'request': request})

@app.post('/add')
def add_task_form(request: Request, title: str = Form(...), description: str = Form(None),
                  due_date: str = Form(None), status: str = Form('pending')):
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO tasks (title, description, due_date, status) VALUES (?, ?, ?, ?)',
                (title, description, due_date, status))
    conn.commit()
    conn.close()
    return RedirectResponse(url='/tasks', status_code=303)

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error('HTTPException: %s', exc.detail)
    return templates.TemplateResponse('error.html', {'request': request, 'detail': exc.detail}, status_code=exc.status_code)
