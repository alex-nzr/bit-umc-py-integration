class UmcSdkError(Exception):
    pass

class UmcSdkConnectionError(UmcSdkError):
    pass

class UmcSdkHttpError(UmcSdkError):
    def __init__(
        self,
        status_code: int,
        reason: str,
        response_body: str,
    ) -> None:
        self.status_code = status_code
        self.reason = reason
        self.response_body = response_body

        super().__init__(
            f"BitMedic HTTP error {status_code}: {reason}"
        )