# Ручная проверка неиспользуемых локальных переменных в исходных тестах

Обход AST: имя имеет присваивание, но не имеет чтения в пределах метода. Это дополнительное свидетельство, не вывод Vulture. Некоторые значения могут намеренно создавать мок или проверять вычисление побочных эффектов.

## TestServerlessAccountManagerAuth.py

- `test_login_success`: `encoded_password` (строка 21)
- `test_call_login_invalid_credentials`: `encodedIncorrect` (строка 43)
- `test_call_login_already_logged_remote`: `encodedIncorrect` (строка 76)
- `test_call_login_already_logged_local`: `encodedIncorrect` (строка 101)
- `test_logout_success`: `encoded_password` (строка 133)
- `test_logout_not_logged_remote`: `encoded_password` (строка 157)
- `test_logout_not_logged_local`: `encoded_password` (строка 185)
- `test_account_manager_init_null_argument_first`: `manager` (строка 212), `data_source` (строка 213)
- `test_logout_incorrect_session`: `encoded_password` (строка 318), `delta_correct_deposit` (строка 321)

## TestServerlessAccountModuleData.py

- `test_withdraw_success`: `init_balance` (строка 129)
- `test_withdraw_exceptions`: `init_balance` (строка 165)
- `test_get_balance_exceptions`: `init_balance` (строка 245)

## TestServerlessClientIntegrationAuth.py

- `test_client_login_correct_success`: `encoded_password` (строка 23)
- `test_client_login_exceptions`: `encoded_password` (строка 48)
- `test_client_logout_login_correct_success`: `encoded_password` (строка 68)
- `test_client_login_login_already_logged`: `encoded_password` (строка 92)
- `test_client_logout_not_logged_remote`: `encoded_password` (строка 118)
- `test_client_logout_not_logged_local`: `encoded_password` (строка 144)
- `test_client_logout_logged_success`: `encoded_password` (строка 165)
- `test_client_logout_exceptions`: `encoded_password` (строка 190)
- `test_client_double_logout_logged_success`: `encoded_password` (строка 214)

## TestServerlessClientIntegrationData.py

- `test_client_get_balance_correct_success`: `encoded_password` (строка 22)
- `test_client_get_balance_local_not_logged_exceptions`: `encoded_password` (строка 44)
- `test_client_get_balance_exceptions`: `encoded_password` (строка 78)
- `test_client_deposit_correct_success`: `encoded_password` (строка 107)
- `test_client_deposit_correct_get_balance_test_success`: `encoded_password` (строка 129)
- `test_client_deposit_local_not_logged_exception`: `encoded_password` (строка 153), `start_balance` (строка 155)
- `test_client_deposit_not_logged_exception_get_balance`: `encoded_password` (строка 184)
- `test_client_deposit_exceptions`: `encoded_password` (строка 223)
- `test_client_deposit_exceptions_get_balance`: `encoded_password` (строка 253)
- `test_withdraw_correct_balance_success`: `encoded_password` (строка 339), `start_balance` (строка 342)
- `test_withdraw_not_logged_exception`: `encoded_password` (строка 371)
- `test_withdraw_not_logged_get_balance`: `encoded_password` (строка 400)
- `test_client_withdraw_exceptions`: `encoded_password` (строка 437), `start_balance` (строка 439)
- `test_client_withdraw_exceptions_get_balance`: `encoded_password` (строка 471)
