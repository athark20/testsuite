import requests


BASE_CASE = {'base_url': 'https://jsonplaceholder.typicode.com', 'path': '/users', 'method': 'GET', 'params': {'path': {}, 'query': {'username': 'Bret'}, 'headers': {}}}


def test_get_users_filtered_200_filter_by_username():
    case = BASE_CASE.copy()
    base_url = case['base_url']
    path = case['path']
    method = case['method']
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
    # Check type for a specific field, handling list-of-objects responses
    value_source = body[0] if isinstance(body, list) and body else body
    if not isinstance(value_source, dict):
        raise AssertionError(
            f"Expected JSON object or list of objects, but got {type(body)}."
        )
    assert 'id' in value_source, f"Expected field 'id' to be present for type check. Keys: {list(value_source.keys())}"
    assert isinstance(value_source['id'], int), f"Expected field 'id' to be of type int, but got {type(value_source['id'])}."
    # Check type for a specific field, handling list-of-objects responses
    value_source = body[0] if isinstance(body, list) and body else body
    if not isinstance(value_source, dict):
        raise AssertionError(
            f"Expected JSON object or list of objects, but got {type(body)}."
        )
    assert 'name' in value_source, f"Expected field 'name' to be present for type check. Keys: {list(value_source.keys())}"
    assert isinstance(value_source['name'], str), f"Expected field 'name' to be of type str, but got {type(value_source['name'])}."
    # Check type for a specific field, handling list-of-objects responses
    value_source = body[0] if isinstance(body, list) and body else body
    if not isinstance(value_source, dict):
        raise AssertionError(
            f"Expected JSON object or list of objects, but got {type(body)}."
        )
    assert 'username' in value_source, f"Expected field 'username' to be present for type check. Keys: {list(value_source.keys())}"
    assert isinstance(value_source['username'], str), f"Expected field 'username' to be of type str, but got {type(value_source['username'])}."
    # Check type for a specific field, handling list-of-objects responses
    value_source = body[0] if isinstance(body, list) and body else body
    if not isinstance(value_source, dict):
        raise AssertionError(
            f"Expected JSON object or list of objects, but got {type(body)}."
        )
    assert 'email' in value_source, f"Expected field 'email' to be present for type check. Keys: {list(value_source.keys())}"
    assert isinstance(value_source['email'], str), f"Expected field 'email' to be of type str, but got {type(value_source['email'])}."
    # Custom expectation (not enforced programmatically): "Every user object in the response array has the 'username' field equal to 'Bret'"
