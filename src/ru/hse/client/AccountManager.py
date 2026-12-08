from collections import deque
from threading import Lock

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse


class AccountManager:
    def __init__(
        self,
        serv: IAuthorizationSource | None,
        server_accounts_data: IAccountDataSource | None,
    ):
        self.server_auth_data: IAuthorizationSource | None = None
        self.server_accounts_data: IAccountDataSource | None = None
        self.exceptions_list: deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: dict[str, Account] = {}
        self.init(serv, server_accounts_data)

    @staticmethod
    def get_encoded_password(password: str | None = None) -> str | None:
        return f"encoded_{password}" if password else None

    def init(
        self,
        auth_source: IAuthorizationSource | None,
        data_source: IAccountDataSource | None,
    ) -> None:
        if self.server_auth_data or self.server_accounts_data:
            raise OperationException(
                OperationResponse(OperationResponse.ALREADY_INITIATED)
            )
        if not auth_source or not data_source:
            raise OperationException(OperationResponse(OperationResponse.NULL_ARGUMENT))
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def _record(self, response: OperationResponse, accepted: set[int]) -> None:
        if response.code not in accepted:
            response = OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
        self.register_exception(OperationException(response))

    def _authenticate(
        self, login: str, password: str, registration: bool
    ) -> Account | None:
        encoded = self.get_encoded_password(password)
        if not login or encoded is None:
            self.register_exception(
                OperationException(OperationResponse(OperationResponse.NULL_ARGUMENT))
            )
            return None
        with self.accounts_lock:
            active = self.active_accounts.get(login)
            if active is not None:
                self._record_duplicate(active, registration)
                return None
            response = self._call_auth(login, encoded, registration)
            return self._store_auth(login, response, registration)

    def _record_duplicate(self, account: Account, registration: bool) -> None:
        if registration:
            response = OperationResponse(OperationResponse.ALREADY_INITIATED)
        else:
            response = OperationResponse(
                OperationResponse.ALREADY_LOGGED, account.active_session
            )
        self.register_exception(OperationException(response))

    def _store_auth(
        self, login: str, response: OperationResponse, registration: bool
    ) -> Account | None:
        body = response.body
        if response.code == OperationResponse.SUCCEED and isinstance(body, Account):
            self.active_accounts[login] = body
            return body
        accepted = {
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.UNDEFINED_ERROR,
            OperationResponse.INCORRECT_RESPONSE,
            OperationResponse.ALREADY_LOGGED,
        }
        if not registration:
            accepted.add(OperationResponse.NO_USER_INCORRECT_PASSWORD)
        self._record(response, accepted)
        return None

    def register(self, login: str, password: str) -> Account | None:
        return self._authenticate(login, password, True)

    def login(self, login: str, password: str) -> Account | None:
        return self._authenticate(login, password, False)

    def _call_auth(
        self, login: str, password: str, registration: bool
    ) -> OperationResponse:
        if registration:
            return self.call_register(login, password)
        return self.call_login(login, password)

    def _account_response(
        self, login: str, response: OperationResponse, registration: bool
    ) -> OperationResponse:
        answer = response.body
        if response.code == OperationResponse.SUCCEED and isinstance(answer, int):
            account = Account(login)
            account.active_session = answer
            account.init_data_storage(self.server_accounts_data)
            return OperationResponse(OperationResponse.SUCCEED, account)
        accepted = {
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.UNDEFINED_ERROR,
        }
        if registration:
            accepted.add(OperationResponse.ALREADY_INITIATED)
        else:
            accepted.update(
                {
                    OperationResponse.NO_USER_INCORRECT_PASSWORD,
                    OperationResponse.ALREADY_LOGGED,
                }
            )
        if response.code in accepted:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def call_register(self, login: str, password: str) -> OperationResponse:
        if self.server_auth_data is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        response = self.server_auth_data.register(login, password)
        return self._account_response(login, response, True)

    def call_login(self, login: str, password: str) -> OperationResponse:
        if self.server_auth_data is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        response = self.server_auth_data.login(login, password)
        return self._account_response(login, response, False)

    def call_logout(self, account: Account) -> OperationResponse:
        if self.server_auth_data is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        session = account.get_active_session()
        if session is None:
            return OperationResponse(OperationResponse.NOT_LOGGED)
        response = self.server_auth_data.logout(account.get_login(), session)
        if response.code in {
            OperationResponse.SUCCEED,
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.UNDEFINED_ERROR,
            OperationResponse.NOT_LOGGED,
            OperationResponse.INCORRECT_SESSION,
        }:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def logout(self, account: Account | None) -> bool:
        if not account or not account.get_login():
            self.register_exception(
                OperationException(OperationResponse(OperationResponse.NULL_ARGUMENT))
            )
            return False
        with self.accounts_lock:
            return self._logout_active(account.get_login())

    def _logout_active(self, login: str) -> bool:
        active = self.active_accounts.get(login)
        if active is None:
            self.register_exception(
                OperationException(OperationResponse(OperationResponse.NOT_LOGGED))
            )
            return False
        response = self.call_logout(active)
        if response.code == OperationResponse.SUCCEED:
            del self.active_accounts[login]
            return True
        self._record(
            response,
            {
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.NOT_LOGGED,
                OperationResponse.INCORRECT_SESSION,
                OperationResponse.INCORRECT_RESPONSE,
            },
        )
        return False

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
