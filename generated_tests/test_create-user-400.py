import requests

BASE_CASE = {'base_url': 'https://api.example.com', 'path': '/users', 'method': 'POST', 'params': {'path': {}, 'query': {}, 'headers': {}}, 'expected_status': 400}

def test_create_user_400_missing_name_field():
    case = BASE_CASE.copy()
    base_url = case['base_url']
    path = case['path']
    method = case['method']
    params = case.get('params', {})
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

    assert response.status_code == 400, (f"Expected status 400 but got {response.status_code}. URL: {url}")
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'name' in body, f"Expected field 'name' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"

def test_create_user_400_missing_email_field():
    case = BASE_CASE.copy()
    base_url = case['base_url']
    path = case['path']
    method = case['method']
    params = case.get('params', {})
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

    assert response.status_code == 400, (f"Expected status 400 but got {response.status_code}. URL: {url}")
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'email' in body, f"Expected field 'email' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"

def test_create_user_400_invalid_field_types():
    case = BASE_CASE.copy()
    base_url = case['base_url']
    path = case['path']
    method = case['method']
    params = case.get('params', {})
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

    assert response.status_code == 400, (f"Expected status 400 but got {response.status_code}. URL: {url}")
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'name' in body, f"Expected field 'name' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'email' in body, f"Expected field 'email' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
