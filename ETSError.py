class ETSError(Exception):
    pass

class AuthError(ETSError):
    def __init__(self, message: str = "账号或密码错误"):
        super().__init__(message)

class NotGotHWListError(ETSError):
    def __init__(self, message:str = "尚未拉取作业列表"):
        super().__init__(message)

class FileNotSavedError(ETSError):
    def __init__(self, message: str = "文件未保存"):
        super().__init__(message)

class IncompleteFilesError(ETSError):
    def __init__(self, message: str = "文件不完整"):
        super().__init__(message)