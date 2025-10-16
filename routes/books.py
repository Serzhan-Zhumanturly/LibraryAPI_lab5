# Барлық API маршруты осы файлда
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional

from apps import crud, schemas
from apps.database import SessionLocal
from apps.models import Book

router = APIRouter(prefix="/books", tags=["Books"])

#Әр сұраныс сайын дереқордың жаңа сессиясын беру
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#Барлық кітаптар
@router.get("/", response_model=list[schemas.Book], status_code=
            status.HTTP_200_OK)
def get_books(db: Session = Depends(get_db)):
    return crud.get_books(db)

#Бір кітап by ID
@router.get("/{book_id}", response_model=schemas.Book, status_code=
            status.HTTP_200_OK)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail="Кітап табылмады")
    return book

#Бір кітап by Author
@router.get("/{book_author}", response_model=schemas.Book, status_code=
            status.HTTP_200_OK)
def get_book_by_author(book_author: str, db: Session = Depends(get_db)):
    book = crud.get_book_by_author(db, book_author)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail="Кітап табылмады")
    return book

# 1. Кітаптарды шығару — іздеу, сұрыптау және беттеу
@router.get("/", response_model=List[schemas.Book])
def get_books(
    author: Optional[str] = Query(None, description="Автор аты бойынша іздеу"),
    title: Optional[str] = Query(None, description="Кітап атауы бойынша іздеу"),
    sort_by_year: Optional[bool] = Query(False, 
                                         description=
                                         "Жыл бойынша сұрыптау(ескіден жаңасына)"),
    page: int = Query(1, ge=1, description="Бет нөмірі"),
    limit: int = Query(5, ge=1, le=50, description="Бір беттегі жазбалар саны"),
    db: Session = Depends(get_db)
):
    query = db.query(Book)

    # Іздеу (title және author)
    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))

    # Сұрыптау
    if sort_by_year:
        query = query.order_by(Book.year)
    else:
        query = query.order_by(Book.id)

    # Беттеу (pagination)
    skip = (page - 1) * limit
    book = query.offset(skip).limit(limit).all()

    return book
        
#Қосу
@router.post("/", response_model=schemas.Book, status_code=
             status.HTTP_201_CREATED)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    #Қолдан жасалған 400 error
    if len(book.title.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Кітап атауы бос болмауы керек!"
        )
    
    if book.year > 2025:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Болашақ жыл енгізңлді қате!"
        )
    
    try:
        return crud.create_book(db, book)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                            detail="Деректер базасында қате")
# def test_500_error():
#     raise Exception("Бұл тест үшін жасалған серер қатесі!")

#Жаңарту
@router.put("/{book_id}", response_model=schemas.Book, status_code=
            status.HTTP_200_OK)
def update_book(book_id: int, updated: schemas.BookCreate, 
                db: Session = Depends (get_db)):
    book = crud.update_book(db, book_id, updated)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Кітап табылмады")
    return book

#Жою 
@router.delete("/{book_id}", status_code=status.HTTP_200_OK)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    success = crud.delete_book(db, book_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail="Кітап табылмады")
    return {"meassage": "Кітап жойылды"}

