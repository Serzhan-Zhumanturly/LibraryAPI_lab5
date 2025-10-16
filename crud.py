from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from apps import models, schemas

#Барлық кітаптарды алу
def get_books(db: Session):
    return db.query(models.Book).all()

#Айди арқылы кітап табу
def get_book(db: Session, book_id: int):
    return db.query(models.Book).filter(models.Book.id == book_id).first()

#Автор аты арқылы табу
def get_book_by_author(db: Session, book_author: str):
    return db.query(models.Book).filter(models.Book.author 
                                        == book_author).first()
#Жаңа кітап қосу
def create_book(db: Session, book: schemas.BookCreate):
    try:
        new_book = models.Book(**book.model_dump())
        db.add(new_book)
        db.commit()
        db.refresh(new_book)
        return new_book
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Деректер базасында қате орын алды"
        )

#Кітапты жаңарту
def update_book(db: Session, book_id: int, updated: schemas.BookCreate):
    db_book = get_book(db, book_id)
    if db_book:
        db_book.title = updated.title
        db_book.author = updated.author
        db_book.year = updated.year
        db.commit()
        db.refresh(db_book)
        return db_book
    return None

#Кітапты жою
def delete_book(db: Session, book_id: int):
    db_book = get_book(db, book_id)
    if db_book:
        db.delete(db_book)
        db.commit()
        return True
    return False

    