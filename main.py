from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import database as db
from classifier import classify_complaint, detect_priority
from rag_engine import SupportRAG
@asynccontextmanager
async def lifespan(app):
    db.init(); yield
app=FastAPI(title='AI Customer Support API',lifespan=lifespan)
@lru_cache(maxsize=1)
def get_rag():return SupportRAG()
class CustomerQuery(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    question:str=Field(min_length=1,max_length=2000)
class TicketUpdate(BaseModel):
    status:Literal['Open','Pending','Resolved']
@app.get('/')
def home():return {'message':'AI Customer Support API'}
@app.get('/health')
def health():return {'status':'running'}
@app.post('/tickets',status_code=201)
def add_ticket(q:CustomerQuery):
    return {'ticket_id':db.create_ticket(q.name,q.question,classify_complaint(q.question),detect_priority(q.question)),'status':'Open'}
@app.get('/tickets')
def all_tickets():return db.read()
@app.get('/tickets/{ticket_id}')
def single(ticket_id:int):
    result=db.read(ticket_id)
    if result is None:raise HTTPException(404,'Ticket not found')
    return result
@app.patch('/tickets/{ticket_id}')
def change(ticket_id:int,data:TicketUpdate):
    if not db.update(ticket_id,data.status):raise HTTPException(404,'Ticket not found')
    return {'status':data.status}
@app.delete('/tickets/{ticket_id}')
def remove(ticket_id:int):
    if not db.delete(ticket_id):raise HTTPException(404,'Ticket not found')
    return {'message':'Ticket deleted'}
@app.post('/chat')
def chat(q:CustomerQuery):
    if not q.question.strip() or not q.name.strip():raise HTTPException(400,'Blank input')
    category=classify_complaint(q.question); priority=detect_priority(q.question)
    try:result=get_rag().ask(q.question)
    except Exception:result={'answer':'AI service unavailable. Human support required.','resolved':False,'sources':[]}
    needs=not result['resolved'] or priority=='High' or category=='Refund'
    ticket_id=db.create_ticket(q.name,q.question,category,priority) if needs else None
    return {'customer':q.name,'question':q.question,'answer':result['answer'],'category':category,'priority':priority,'needs_human_support':needs,'ticket_created':ticket_id is not None,'ticket_id':ticket_id,'sources':result['sources']}
