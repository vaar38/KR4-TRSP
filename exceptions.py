from fastapi import HTTPException

class CustomExceptionA(HTTPException):
    def __init__(self, detail: str = "Custom Exception A occurred"):
        super().__init__(status_code=400, detail=detail)

class CustomExceptionB(HTTPException):
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(status_code=404, detail=detail)

class ResourceNotFoundError(HTTPException):
    def __init__(self, resource_id: int):
        super().__init__(
            status_code=404,
            detail=f"Resource with id {resource_id} not found"
        )