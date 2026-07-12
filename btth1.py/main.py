from fastapi import FastAPI, status, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from models import Base, RepointItem
from database import engine, get_db
from service import (
    api_repoint,
    get_all_item,
    get_deltal_item,
    delete_item,
    update_item,
    create_item,
)
from sqlalchemy.orm import Session

app = FastAPI()

Base.metadata.create_all(engine)


@app.exception_handler(RequestValidationError)
def validate_request_error(req: Request, exc: RequestValidationError):
    repoint = api_repoint(
        req=req,
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        message="Sai kiểu dữ liệu",
        error=exc.errors(),
    )
    return JSONResponse(status_code=repoint.status_code, content=repoint.model_dump())


@app.exception_handler(HTTPException)
def validate_httpexception(req: Request, exc: HTTPException):
    repoint = api_repoint(
        req=req, status_code=exc.status_code, message="Faile", error=exc.detail
    )
    return JSONResponse(status_code=repoint.status_code, content=repoint.model_dump())


@app.exception_handler(Exception)
def validate_exception(req: Request, exc: Exception):
    repoint = api_repoint(
        req=req,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Lỗi hệ thống",
        error=str(exc),
    )
    return JSONResponse(status_code=repoint.status_code, content=repoint.model_dump())


# Lấy danh sách toàn bộ món ăn
@app.get("/menu-items")
def get_all_menu(req: Request, db: Session = Depends(get_db)):
    data = get_all_item(req=req, db=db)
    return data


# Lấy thông tin chi tiết một món ăn
@app.get("/menu-items/{item_id}")
def get_detal_menu_item(req: Request, item_id: int, db: Session = Depends(get_db)):
    data = get_deltal_item(req=req, db=db, item_id=item_id)
    return data


# Xóa món ăn khỏi hệ thống
@app.delete("/menu-items/{item_id}")
def deleta_menu_item(req: Request, item_id: int, db: Session = Depends(get_db)):
    data = delete_item(req=req, db=db, item_id=item_id)
    return data


# Thêm món ăn mới
@app.post("/menu-items")
def create_menu_item(req: Request, item_in: RepointItem, db: Session = Depends(get_db)):
    data = create_item(req=req, new_item=item_in, db=db)
    return data


# Cập nhật món ăn theo ID
@app.put("/menu-items/{item_id}")
def update_menu_item(
    req: Request, item_id: int, item_in: RepointItem, db: Session = Depends(get_db)
):
    data = update_item(req=req, db=db, item_id=item_id, update_data=item_in)
    return data
