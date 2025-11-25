from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas import Todo as TodoSchema, TodoCreate
from db import sessionLocal, Base, engine
from models import Todo

Base.metadata.create_all(bind=engine)

app = FastAPI()

#Dependenc for db session
def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

#POST - create TODO
@app.post("/todos", response_model=TodoSchema)
def create(todo: TodoCreate, db: Session= Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

#GET - get All todos
@app.get("/todos", response_model=list[TodoSchema])
def read_all(db: Session= Depends(get_db)):
    return db.query(Todo).all()

#GET - get single todo
@app.get("/todo/{todo_id}", response_model=TodoSchema)
def read_todo(todo_id: int, db: Session=Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo 
        
#PUT - update todo
@app.put("/todos/{todo_id}", response_model=TodoSchema)
def update_todo(todo_id: int, updated: TodoCreate, db: Session=Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    for key,value in updated.dict().items():
        setattr(todo, key, value)
        db.commit()
        db.refresh(todo)
        return todo
    
#DELETE - delete todo
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id:int, db: Session=Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    # db.refresh()
    return "Todo deleted successfully"