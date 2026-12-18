class AppException(Exception):

    def __init__(
        self,
        message: str,
        status_code: int = 400
    ):
        self.message = message
        self.status_code = status_code

        super().__init__(message)


class NotFoundException(AppException):

    def __init__(self, message: str):
        super().__init__(message, 404)


class ConflictException(AppException):

    def __init__(self, message: str):
        super().__init__(message, 409)


class BusinessRuleException(AppException):

    def __init__(self, message: str):
        super().__init__(message, 422)
        
    

class LLMUnavailableException(AppException):

    def __init__(self):
        super().__init__("LLM service is unavailable", 503)


class LLMTimeoutException(AppException):

    def __init__(self):
        super().__init__("LLM service request timed out", 504)


class LLMResponseException(AppException):

    def __init__(self):
        super().__init__("Invalid response from LLM service", 502)


class LLMInputException(AppException):

    def __init__(self):
        super().__init__(
            "The model rejected the request. Try a shorter message or history.",
            422
        )