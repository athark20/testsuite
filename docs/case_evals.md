# Real Case Evaluations – api-testgen


---

### Run: 2025-11-18T09:13:31 – GET-USER-200 (jira-text)

**Input file** : `specs\jira_get_user_200.txt`
**Status**     : PASSED
**Overall**    : passed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users/{id}`
**Failure step** : n/a

#### Scenarios

- 1) ✅ valid_user_id – passed

#### Pytest

- exit_code: 0

---

### Run: 2025-11-18T09:16:59 – CREATE-USER-201 (jira-text)

**Input file** : `specs\jira_create_user_201.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `POST https://jsonplaceholder.typicode.com/users`
**Failure step** : n/a

#### Scenarios

- 1) ❌ create_user_success – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
        path_params = dict(params.get('path', {}))
        query_params = dict(params.get('query', {}))
        headers = dict(params.get('headers', {}))
    
        overrides = {'path': {}, 'query': {}, 'headers': {}}
        for lvl, mapping in overrides.items():
            if lvl == 'path':
                path_params.update(mapping)
            elif lvl == 'query':
                query_params.update(mapping)
            elif lvl == 'headers':
                headers.update(mapping)
    
        path = path.format(**path_params)
        url = base_url.rstrip('/') + path
    
        response = requests.request(method, url, params=query_params, headers=headers)
        content_type = response.headers.get('Content-Type', '')
        if 'application/json' in content_type:
            try:
                body = response.json()
            except Exception as e:
                raise AssertionError(
                    f'Expected JSON response but failed to decode: {e}. '
                    f'Status: {response.status_code}, Text: {response.text[:500]!r}'
                )
        else:
            body = None
    
        assert response.status_code == 201, (f"Expected status 201 but got {response.status_code}. URL: {url}")
        assert body is not None, "Expected JSON body but got None or non-JSON response."
        assert 'id' in body, f"Expected field 'id' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
>       assert 'name' in body, f"Expected field 'name' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
E       AssertionError: Expected field 'name' in response JSON, but it was missing. Body keys: ['id']
E       assert 'name' in {'id': 11}

generated_tests\test_create-user-201.py:43: AssertionError
=========================== short test summary info ===========================
FAILED generated_tests/test_create-user-201.py::test_create_user_201_create_user_success
1 failed in 1.07s
```

---

### Run: 2025-11-18T09:18:06 – CREATE-USER-400 (jira-text)

**Input file** : `specs\jira_create_user_400_validation.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `POST https://api.example.com/users`
**Failure step** : n/a

#### Scenarios

- 1) ❌ missing_name_field – failed
- 2) ❌ missing_email_field – failed
- 3) ❌ invalid_field_types – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
                url=url,
                body=request.body,
                headers=request.headers,
                redirect=False,
                assert_same_host=False,
                preload_content=False,
                decode_content=False,
                retries=self.max_retries,
                timeout=timeout,
                chunked=chunked,
            )
    
        except (ProtocolError, OSError) as err:
            raise ConnectionError(err, request=request)
    
        except MaxRetryError as e:
            if isinstance(e.reason, ConnectTimeoutError):
                # TODO: Remove this in 3.0.0: see #2811
                if not isinstance(e.reason, NewConnectionError):
                    raise ConnectTimeout(e, request=request)
    
            if isinstance(e.reason, ResponseError):
                raise RetryError(e, request=request)
    
            if isinstance(e.reason, _ProxyError):
                raise ProxyError(e, request=request)
    
            if isinstance(e.reason, _SSLError):
                # This branch is for urllib3 v1.22 and later.
                raise SSLError(e, request=request)
    
>           raise ConnectionError(e, request=request)
E           requests.exceptions.ConnectionError: HTTPSConnectionPool(host='api.example.com', port=443): Max retries exceeded with url: /users (Caused by NameResolutionError("<urllib3.connection.HTTPSConnection object at 0x0000021B7CD73890>: Failed to resolve 'api.example.com' ([Errno 11001] getaddrinfo failed)"))

..\.venv\Lib\site-packages\requests\adapters.py:677: ConnectionError
=========================== short test summary info ===========================
FAILED generated_tests/test_create-user-400.py::test_create_user_400_missing_name_field
FAILED generated_tests/test_create-user-400.py::test_create_user_400_missing_email_field
FAILED generated_tests/test_create-user-400.py::test_create_user_400_invalid_field_types
3 failed in 1.18s
```

---

### Run: 2025-11-18T09:18:48 – GET-ORDERS-PAGINATION-200 (jira-text)

**Input file** : `specs\jira_get_orders_pagination_200.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://api.example.com/orders`
**Failure step** : n/a

#### Scenarios

- 1) ❌ pagination_metadata_check – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
            resp = conn.urlopen(
                method=request.method,
                url=url,
                body=request.body,
                headers=request.headers,
                redirect=False,
                assert_same_host=False,
                preload_content=False,
                decode_content=False,
                retries=self.max_retries,
                timeout=timeout,
                chunked=chunked,
            )
    
        except (ProtocolError, OSError) as err:
            raise ConnectionError(err, request=request)
    
        except MaxRetryError as e:
            if isinstance(e.reason, ConnectTimeoutError):
                # TODO: Remove this in 3.0.0: see #2811
                if not isinstance(e.reason, NewConnectionError):
                    raise ConnectTimeout(e, request=request)
    
            if isinstance(e.reason, ResponseError):
                raise RetryError(e, request=request)
    
            if isinstance(e.reason, _ProxyError):
                raise ProxyError(e, request=request)
    
            if isinstance(e.reason, _SSLError):
                # This branch is for urllib3 v1.22 and later.
                raise SSLError(e, request=request)
    
>           raise ConnectionError(e, request=request)
E           requests.exceptions.ConnectionError: HTTPSConnectionPool(host='api.example.com', port=443): Max retries exceeded with url: /orders?page=1&pageSize=10 (Caused by NameResolutionError("<urllib3.connection.HTTPSConnection object at 0x000001B64388E510>: Failed to resolve 'api.example.com' ([Errno 11001] getaddrinfo failed)"))

..\.venv\Lib\site-packages\requests\adapters.py:677: ConnectionError
=========================== short test summary info ===========================
FAILED generated_tests/test_get-orders-pagination-200.py::test_get_orders_pagination_200_pagination_metadata_check
1 failed in 0.31s
```

---

### Run: 2025-11-18T09:19:19 – GET-PROFILE-401 (jira-text)

**Input file** : `specs\jira_get_profile_401.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://api.example.com/profile`
**Failure step** : n/a

#### Scenarios

- 1) ❌ no_auth_token – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
            resp = conn.urlopen(
                method=request.method,
                url=url,
                body=request.body,
                headers=request.headers,
                redirect=False,
                assert_same_host=False,
                preload_content=False,
                decode_content=False,
                retries=self.max_retries,
                timeout=timeout,
                chunked=chunked,
            )
    
        except (ProtocolError, OSError) as err:
            raise ConnectionError(err, request=request)
    
        except MaxRetryError as e:
            if isinstance(e.reason, ConnectTimeoutError):
                # TODO: Remove this in 3.0.0: see #2811
                if not isinstance(e.reason, NewConnectionError):
                    raise ConnectTimeout(e, request=request)
    
            if isinstance(e.reason, ResponseError):
                raise RetryError(e, request=request)
    
            if isinstance(e.reason, _ProxyError):
                raise ProxyError(e, request=request)
    
            if isinstance(e.reason, _SSLError):
                # This branch is for urllib3 v1.22 and later.
                raise SSLError(e, request=request)
    
>           raise ConnectionError(e, request=request)
E           requests.exceptions.ConnectionError: HTTPSConnectionPool(host='api.example.com', port=443): Max retries exceeded with url: /profile (Caused by NameResolutionError("<urllib3.connection.HTTPSConnection object at 0x000001451AB5E510>: Failed to resolve 'api.example.com' ([Errno 11001] getaddrinfo failed)"))

..\.venv\Lib\site-packages\requests\adapters.py:677: ConnectionError
=========================== short test summary info ===========================
FAILED generated_tests/test_get-profile-401.py::test_get_profile_401_no_auth_token
1 failed in 0.36s
```

---

### Run: 2025-11-18T09:19:50 – GET-USER-200 (jira-text)

**Input file** : `specs\jira_get_user_200.txt`
**Status**     : PASSED
**Overall**    : passed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users/{id}`
**Failure step** : n/a

#### Scenarios

- 1) ✅ valid_user_id – passed

#### Pytest

- exit_code: 0

---

### Run: 2025-11-18T09:20:16 – GET-USER-404 (jira-text)

**Input file** : `specs\jira_get_user_404.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users/{id}`
**Failure step** : n/a

#### Scenarios

- 1) ❌ non_existing_user_returns_404 – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
        params = case.get('params', {})
        path_params = dict(params.get('path', {}))
        query_params = dict(params.get('query', {}))
        headers = dict(params.get('headers', {}))
    
        overrides = {'path': {'id': 99999}, 'query': {}, 'headers': {}}
        for lvl, mapping in overrides.items():
            if lvl == 'path':
                path_params.update(mapping)
            elif lvl == 'query':
                query_params.update(mapping)
            elif lvl == 'headers':
                headers.update(mapping)
    
        path = path.format(**path_params)
        url = base_url.rstrip('/') + path
    
        response = requests.request(method, url, params=query_params, headers=headers)
        content_type = response.headers.get('Content-Type', '')
        if 'application/json' in content_type:
            try:
                body = response.json()
            except Exception as e:
                raise AssertionError(
                    f'Expected JSON response but failed to decode: {e}. '
                    f'Status: {response.status_code}, Text: {response.text[:500]!r}'
                )
        else:
            body = None
    
        assert response.status_code == 404, (f"Expected status 404 but got {response.status_code}. URL: {url}")
        assert body is not None, "Expected JSON body but got None or non-JSON response."
>       assert 'error' in body, f"Expected field 'error' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
E       AssertionError: Expected field 'error' in response JSON, but it was missing. Body keys: []
E       assert 'error' in {}

generated_tests\test_get-user-404.py:42: AssertionError
=========================== short test summary info ===========================
FAILED generated_tests/test_get-user-404.py::test_get_user_404_non_existing_user_returns_404
1 failed in 1.58s
```

---

### Run: 2025-11-18T09:20:52 – GET-USER-ORDER-200 (jira-text)

**Input file** : `specs\jira_get_user_order_200.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://api.example.com/users/{userId}/orders/{orderId}`
**Failure step** : n/a

#### Scenarios

- 1) ❌ valid_user_order – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
            resp = conn.urlopen(
                method=request.method,
                url=url,
                body=request.body,
                headers=request.headers,
                redirect=False,
                assert_same_host=False,
                preload_content=False,
                decode_content=False,
                retries=self.max_retries,
                timeout=timeout,
                chunked=chunked,
            )
    
        except (ProtocolError, OSError) as err:
            raise ConnectionError(err, request=request)
    
        except MaxRetryError as e:
            if isinstance(e.reason, ConnectTimeoutError):
                # TODO: Remove this in 3.0.0: see #2811
                if not isinstance(e.reason, NewConnectionError):
                    raise ConnectTimeout(e, request=request)
    
            if isinstance(e.reason, ResponseError):
                raise RetryError(e, request=request)
    
            if isinstance(e.reason, _ProxyError):
                raise ProxyError(e, request=request)
    
            if isinstance(e.reason, _SSLError):
                # This branch is for urllib3 v1.22 and later.
                raise SSLError(e, request=request)
    
>           raise ConnectionError(e, request=request)
E           requests.exceptions.ConnectionError: HTTPSConnectionPool(host='api.example.com', port=443): Max retries exceeded with url: /users/123/orders/456 (Caused by NameResolutionError("<urllib3.connection.HTTPSConnection object at 0x0000011E86E0E510>: Failed to resolve 'api.example.com' ([Errno 11001] getaddrinfo failed)"))

..\.venv\Lib\site-packages\requests\adapters.py:677: ConnectionError
=========================== short test summary info ===========================
FAILED generated_tests/test_get-user-order-200.py::test_get_user_order_200_valid_user_order
1 failed in 0.33s
```

---

### Run: 2025-11-18T09:21:14 – unknown (jira-text)

**Input file** : `specs\jira_get_user_filtered_query.txt`
**Status**     : FAILED
**Failure step** : STEP 1 (spec/Jira parse)
**Error**        : [Errno 2] No such file or directory: 'specs\\jira_get_user_filtered_query.txt'

---

### Run: 2025-11-18T09:21:52 – GET-USERS-FILTERED-200 (jira-text)

**Input file** : `specs\jira_get_users_filtered_query.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users`
**Failure step** : n/a

#### Scenarios

- 1) ❌ filter_by_username – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
        params = case.get('params', {})
        path_params = dict(params.get('path', {}))
        query_params = dict(params.get('query', {}))
        headers = dict(params.get('headers', {}))
    
        overrides = {'path': {}, 'query': {'username': 'Bret'}, 'headers': {}}
        for lvl, mapping in overrides.items():
            if lvl == 'path':
                path_params.update(mapping)
            elif lvl == 'query':
                query_params.update(mapping)
            elif lvl == 'headers':
                headers.update(mapping)
    
        path = path.format(**path_params)
        url = base_url.rstrip('/') + path
    
        response = requests.request(method, url, params=query_params, headers=headers)
        content_type = response.headers.get('Content-Type', '')
        if 'application/json' in content_type:
            try:
                body = response.json()
            except Exception as e:
                raise AssertionError(
                    f'Expected JSON response but failed to decode: {e}. '
                    f'Status: {response.status_code}, Text: {response.text[:500]!r}'
                )
        else:
            body = None
    
        assert response.status_code == 200, (f"Expected status 200 but got {response.status_code}. URL: {url}")
        assert body is not None, "Expected JSON body but got None or non-JSON response."
>       assert 'id' in body, f"Expected field 'id' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
E       AssertionError: Expected field 'id' in response JSON, but it was missing. Body keys: <class 'list'>
E       assert 'id' in [{'address': {'city': 'Gwenborough', 'geo': {'lat': '-37.3159', 'lng': '81.1496'}, 'street': 'Kulas Light', 'suite': '...se': 'Multi-layered client-server neural-net', 'name': 'Romaguera-Crona'}, 'email': 'Sincere@april.biz', 'id': 1, ...}]

generated_tests\test_get-users-filtered-200.py:42: AssertionError
=========================== short test summary info ===========================
FAILED generated_tests/test_get-users-filtered-200.py::test_get_users_filtered_200_filter_by_username
1 failed in 1.25s
```

---

### Run: 2025-11-18T09:42:02 – GET-USER-404 (jira-text)

**Input file** : `specs\jira_get_user_404.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users/{id}`
**Failure step** : n/a

#### Scenarios

- 1) ❌ non_existing_user_returns_404_with_error_message – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
        params = case.get('params', {})
        path_params = dict(params.get('path', {}))
        query_params = dict(params.get('query', {}))
        headers = dict(params.get('headers', {}))
    
        overrides = {'path': {'id': 99999}, 'query': {}, 'headers': {}}
        for lvl, mapping in overrides.items():
            if lvl == 'path':
                path_params.update(mapping)
            elif lvl == 'query':
                query_params.update(mapping)
            elif lvl == 'headers':
                headers.update(mapping)
    
        path = path.format(**path_params)
        url = base_url.rstrip('/') + path
    
        response = requests.request(method, url, params=query_params, headers=headers)
        content_type = response.headers.get('Content-Type', '')
        if 'application/json' in content_type:
            try:
                body = response.json()
            except Exception as e:
                raise AssertionError(
                    f'Expected JSON response but failed to decode: {e}. '
                    f'Status: {response.status_code}, Text: {response.text[:500]!r}'
                )
        else:
            body = None
    
        assert response.status_code == 404, (f"Expected status 404 but got {response.status_code}. URL: {url}")
        assert body is not None, "Expected JSON body but got None or non-JSON response."
>       assert 'error' in body, f"Expected field 'error' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
E       AssertionError: Expected field 'error' in response JSON, but it was missing. Body keys: []
E       assert 'error' in {}

generated_tests\test_get-user-404.py:42: AssertionError
=========================== short test summary info ===========================
FAILED generated_tests/test_get-user-404.py::test_get_user_404_non_existing_user_returns_404_with_error_message
1 failed in 1.05s
```

---

### Run: 2025-11-18T09:46:04 – GET-USER-404 (jira-text)

**Input file** : `specs\jira_get_user_404.txt`
**Status**     : PASSED
**Overall**    : passed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users/{id}`
**Failure step** : n/a

#### Scenarios

- 1) ✅ non_existing_user_id_returns_404 – passed

#### Pytest

- exit_code: 0

---

### Run: 2025-11-18T09:51:40 – GET-USERS-FILTERED-200 (jira-text)

**Input file** : `specs\jira_get_users_filtered_query.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users`
**Failure step** : n/a

#### Scenarios

- 1) ❌ filtered_users_by_username – failed

#### Pytest

- exit_code: 1
- stdout (trimmed):
```
        params = case.get('params', {})
        path_params = dict(params.get('path', {}))
        query_params = dict(params.get('query', {}))
        headers = dict(params.get('headers', {}))
    
        overrides = {'path': {}, 'query': {'username': 'Bret'}, 'headers': {}}
        for lvl, mapping in overrides.items():
            if lvl == 'path':
                path_params.update(mapping)
            elif lvl == 'query':
                query_params.update(mapping)
            elif lvl == 'headers':
                headers.update(mapping)
    
        path = path.format(**path_params)
        url = base_url.rstrip('/') + path
    
        response = requests.request(method, url, params=query_params, headers=headers)
        content_type = response.headers.get('Content-Type', '')
        if 'application/json' in content_type:
            try:
                body = response.json()
            except Exception as e:
                raise AssertionError(
                    f'Expected JSON response but failed to decode: {e}. '
                    f'Status: {response.status_code}, Text: {response.text[:500]!r}'
                )
        else:
            body = None
    
        assert response.status_code == 200, (f"Expected status 200 but got {response.status_code}. URL: {url}")
        assert body is not None, "Expected JSON body but got None or non-JSON response."
>       assert 'id' in body, f"Expected field 'id' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
E       AssertionError: Expected field 'id' in response JSON, but it was missing. Body keys: <class 'list'>
E       assert 'id' in [{'address': {'city': 'Gwenborough', 'geo': {'lat': '-37.3159', 'lng': '81.1496'}, 'street': 'Kulas Light', 'suite': '...se': 'Multi-layered client-server neural-net', 'name': 'Romaguera-Crona'}, 'email': 'Sincere@april.biz', 'id': 1, ...}]

generated_tests\test_get-users-filtered-200.py:42: AssertionError
=========================== short test summary info ===========================
FAILED generated_tests/test_get-users-filtered-200.py::test_get_users_filtered_200_filtered_users_by_username
1 failed in 0.94s
```

---

### Run: 2025-11-18T09:55:14 – GET-USERS-FILTERED-200 (jira-text)

**Input file** : `specs\jira_get_users_filtered_query.txt`
**Status**     : FAILED
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users`
**Failure step** : STEP 3 (codegen)
**Error**        : 'dict' object has no attribute 'path'

---

### Run: 2025-11-18T10:03:31 – GET-USERS-FILTERED-200 (jira-text)

**Input file** : `specs\jira_get_users_filtered_query.txt`
**Status**     : PASSED
**Overall**    : failed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users`
**Failure step** : n/a

#### Scenarios

- 1) ❌ filtered_users_by_username – failed

#### Pytest

- exit_code: 2
- stdout (trimmed):
```

=================================== ERRORS ====================================
_______ ERROR collecting generated_tests/test_get-users-filtered-200.py _______
..\.venv\Lib\site-packages\_pytest\python.py:507: in importtestmodule
    mod = import_path(
..\.venv\Lib\site-packages\_pytest\pathlib.py:587: in import_path
    importlib.import_module(module_name)
C:\Python313\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
<frozen importlib._bootstrap>:1387: in _gcd_import
    ???
<frozen importlib._bootstrap>:1360: in _find_and_load
    ???
<frozen importlib._bootstrap>:1331: in _find_and_load_unlocked
    ???
<frozen importlib._bootstrap>:935: in _load_unlocked
    ???
..\.venv\Lib\site-packages\_pytest\assertion\rewrite.py:188: in exec_module
    source_stat, co = _rewrite_test(fn, self.config)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
..\.venv\Lib\site-packages\_pytest\assertion\rewrite.py:357: in _rewrite_test
    tree = ast.parse(source, filename=strfn)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
C:\Python313\Lib\ast.py:54: in parse
    return compile(source, filename, mode, flags,
E     File "D:\Downloads\Test-Suite\api-testgen\generated_tests\test_get-users-filtered-200.py", line 7
E       def test_get-users-filtered-200_filtered_users_by_username():
E                                      ^
E   SyntaxError: invalid decimal literal
=========================== short test summary info ===========================
ERROR generated_tests/test_get-users-filtered-200.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.22s
```

---

### Run: 2025-11-18T10:05:53 – GET-USERS-FILTERED-200 (jira-text)

**Input file** : `specs\jira_get_users_filtered_query.txt`
**Status**     : PASSED
**Overall**    : passed
**Endpoint**   : `GET https://jsonplaceholder.typicode.com/users`
**Failure step** : n/a

#### Scenarios

- 1) ✅ filter_by_username – passed

#### Pytest

- exit_code: 0
