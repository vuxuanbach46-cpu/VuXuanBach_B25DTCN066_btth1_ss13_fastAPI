from models import ApiRepoint, MenuItem, RepointItem
from fastapi import FastAPI, Request, status, HTTPException
from datetime import datetime
from sqlalchemy.orm import Session


def api_repoint(req: Request, status_code: int, message: str, data=None, error=None):
    return ApiRepoint(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path=req.url.path,
    )


def get_all_item(req: Request, db: Session):
    item = db.query(MenuItem).all()

    if not item:
        return api_repoint(
            req=req, status_code=status.HTTP_200_OK, message="Không có món ăn nào"
        )

    data_repoint = [RepointItem.model_validate(i).model_dump() for i in item]

    return api_repoint(
        req=req,
        status_code=status.HTTP_200_OK,
        message="Thông tin toàn bộ sản phẩm",
        data=data_repoint,
    )


# Lấy thông tin chi tiết một món ăn
def get_deltal_item(req: Request, db: Session, item_id: int):
    find_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()

    if find_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tồn tại ID món ăn {item_id}",
        )

    data_repoint = RepointItem.model_validate(find_item).model_dump()

    return api_repoint(
        req=req,
        status_code=status.HTTP_200_OK,
        message="Thông tin chi tiết sản phẩm ",
        data=data_repoint,
    )


# Xóa món ăn khỏi hệ thống
def delete_item(req: Request, db: Session, item_id: int):
    find_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()

    if find_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy id sản phẩm cần xóa",
        )

    # chuẩn hóa dữ liệu về dạng dict để trả về
    data_repoint = RepointItem.model_validate(find_item).model_dump()
    try:
        db.delete(find_item)
        db.commit()
    except:
        db.rollback()

    return api_repoint(
        req=req,
        status_code=status.HTTP_200_OK,
        message="Xóa thành công",
        data=data_repoint,
    )


# Thêm món ăn mới
def create_item(req: Request, new_item: RepointItem, db: Session):
    # Kiểm tra mã sản phẩm trùng
    duplicate_code = (
        db.query(MenuItem)
        .filter(MenuItem.dish_code.lower() == new_item.dish_code.lower())
        .first()
    )

    if duplicate_code is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Mã sản phẩm đã tồn tại"
        )

    db.add(MenuItem(**new_item.model_dump()))
    db.commit()
    db.refresh(new_item)

    data_repoint = RepointItem.model_validate(new_item).model_dump()

    return api_repoint(
        req=req,
        status_code=status.HTTP_201_CREATED,
        message="Thêm mới thành công",
        data=data_repoint,
    )


# Cập nhật thông tin món ăn
def update_item(req: Request, db: Session, item_id: int, update_data: RepointItem):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    
    if db_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Không tìm thấy món ăn cần cập nhật"
        )
        
    if update_data.dish_code.lower() != db_item.dish_code.lower():
        duplicate_code = (
            db.query(MenuItem)
            .filter(MenuItem.dish_code.lower() == update_data.dish_code.lower())
            .first()
        )
        if duplicate_code is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, 
                detail="Mã sản phẩm mới cập nhật đã tồn tại trong hệ thống"
            )

    new_data_dict = update_data.model_dump(exclude_unset=True)
    
    for key, value in new_data_dict.items():
        setattr(db_item, key, value)
        
    db.commit()
    db.refresh(db_item)
    
    data_repoint = RepointItem.model_validate(db_item).model_dump()
    
    return api_repoint(
        req=req,
        status_code=status.HTTP_200_OK,
        message="Cập nhật món ăn thành công",
        data=data_repoint
    )