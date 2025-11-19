import requests

BASE_CASE = {'base_url': 'https://api.example.com', 'path': '/profile', 'method': 'GET', 'params': {'path': {}, 'query': {}, 'headers': {}}, 'expected_status': 401}

def test_get_profile_401_no_auth_token():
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

    assert response.status_code == 401, (f"Expected status 401 but got {response.status_code}. URL: {url}")
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'error' in body, f"Expected field 'error' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'error' in body, f"Expected field 'error' in response JSON for type check, but it was missing."
    assert isinstance(body['error'], str), f"Expected field 'error' to have type str, but got {type(body['error']).__name__}: {body['error']!r}"
