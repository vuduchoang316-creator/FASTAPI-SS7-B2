from fastapi import FastAPI,HTTPException,status,Request
from pydantic import BaseModel
from datetime import datetime 
from typing import Optional , Any 
from fastapi.responses import JSONResponse


app = FastAPI()

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any] = None
    errors: Optional[Any] = None
    time_stamp: str
    path: str

orders_list = [
    {"id": 1, "code": "SP001", "payment_status": "PAID", "method": "BANK_TRANSFER"},
    {"id": 2, "code": "SP002", "payment_status": "UNPAID", "method": "NONE"}
]


def create_response(request,status_code:int,message:str,data = None , errors = None):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data = data,
        errors = errors,
        time_stamp= datetime.now().isoformat(),
        path=request.url.path
    )

@app.exception_handler(Exception)
def global_exception_handler(
    request: Request,
    exc:Exception
):
    response = create_response(
                    request,
                    status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "Failed",
                    errors= str(exc),
                )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump()
    )

@app.exception_handler(HTTPException)
def http_exception_handler(
    request:Request,
    exc:HTTPException
):
    response = create_response(
        request,
        exc.status_code,
        "Failed",
        errors = exc.detail
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )

@app.get('/orders/{order_id}/payment')
def search_order(
    request:Request,
    order_id:int
):

    order = next((order for order in orders_list if order["id"] == order_id),None)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    return create_response(
        request,
        status.HTTP_200_OK,
        "Success",
        order
    )