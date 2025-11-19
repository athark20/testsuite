import requests

BASE_CASE = {'base_url': 'https://jsonplaceholder.typicode.com', 'path': '/users/{id}', 'method': 'GET', 'params': {'path': {'id': 1}, 'query': {}, 'headers': {}}, 'expected_status': 200}

def test_get_user_200_valid_user_id():
    case = BASE_CASE.copy()
    base_url = case['base_url']
    path = case['path']
    method = case['method']
    params = case.get('params', {})
    path_params = dict(params.get('path', {}))
    query_params = dict(params.get('query', {}))
    headers = dict(params.get('headers', {}))

    overrides = {'path': {'id': 1}, 'query': {}, 'headers': {}}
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
    assert 'id' in body, f"Expected field 'id' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'name' in body, f"Expected field 'name' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'username' in body, f"Expected field 'username' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'email' in body, f"Expected field 'email' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'id' in body, f"Expected field 'id' in response JSON for type check, but it was missing."
    assert isinstance(body['id'], int), f"Expected field 'id' to have type int, but got {type(body['id']).__name__}: {body['id']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'name' in body, f"Expected field 'name' in response JSON for type check, but it was missing."
    assert isinstance(body['name'], str), f"Expected field 'name' to have type str, but got {type(body['name']).__name__}: {body['name']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'username' in body, f"Expected field 'username' in response JSON for type check, but it was missing."
    assert isinstance(body['username'], str), f"Expected field 'username' to have type str, but got {type(body['username']).__name__}: {body['username']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'email' in body, f"Expected field 'email' in response JSON for type check, but it was missing."
    assert isinstance(body['email'], str), f"Expected field 'email' to have type str, but got {type(body['email']).__name__}: {body['email']!r}"
