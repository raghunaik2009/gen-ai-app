class StatusCodes:
    #File Upload Status codes
    STATUS_READY: str = "ready"
    STATUS_INVALID_FORMAT: str = "invalid_format"
    STATUS_ERROR: str = "error"

    #CR Status codes
    CR_STATUS_PENDING: str = "Pending"
    CR_STATUS_INPROGRESS: str = "InProgress"
    CR_STATUS_COMPLETED: str = "Completed"
    CR_STATUS_ERROR: str = "Error"

    #DB Operation Flag
    DB_OPS_SUCCESS = "Success"
    DB_OPS_FAILED = "Failed"
    
    #HTTP status codes
    SUCCESS = 200
    CLIENT_ERROR = 400
    SERVER_ERROR = 500
    UNSUPPORTED_FILE = 415
    EXPECTATION_FAILED = 417
    