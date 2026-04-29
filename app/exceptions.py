class AppBaseException(Exception):
    def __init__(self, status_code: int, error_code: str, message: str) -> None:
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        super().__init__(message)


class CustomExceptionA(AppBaseException):
    def __init__(self, message: str = 'Custom exception A was triggered') -> None:
        super().__init__(status_code=409, error_code='CUSTOM_A', message=message)


class CustomExceptionB(AppBaseException):
    def __init__(self, message: str = 'Requested resource was not found') -> None:
        super().__init__(status_code=404, error_code='CUSTOM_B', message=message)
