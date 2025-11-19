import requests

BASE_CASE = {'base_url': 'https://api.example.com', 'path': '/users/{userId}/orders/{orderId}', 'method': 'GET', 'params': {'path': {'userId': 123, 'orderId': 456}, 'query': {}, 'headers': {}}, 'expected_status': 200}

def test_get_user_order_200_valid_user_order():
    case = BASE_CASE.copy()
    base_url = case['base_url']
    path = case['path']
    method = case['method']
    params = case.get('params', {})
    path_params = dict(params.get('path', {}))
    query_params = dict(params.get('query', {}))
    headers = dict(params.get('headers', {}))

    overrides = {'path': {'userId': 123, 'orderId': 456}, 'query': {}, 'headers': {}}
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
    assert 'orderId' in body, f"Expected field 'orderId' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'userId' in body, f"Expected field 'userId' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'status' in body, f"Expected field 'status' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'totalAmount' in body, f"Expected field 'totalAmount' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'orderId' in body, f"Expected field 'orderId' in response JSON for type check, but it was missing."
    assert isinstance(body['orderId'], int), f"Expected field 'orderId' to have type int, but got {type(body['orderId']).__name__}: {body['orderId']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'userId' in body, f"Expected field 'userId' in response JSON for type check, but it was missing."
    assert isinstance(body['userId'], int), f"Expected field 'userId' to have type int, but got {type(body['userId']).__name__}: {body['userId']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'status' in body, f"Expected field 'status' in response JSON for type check, but it was missing."
    assert isinstance(body['status'], str), f"Expected field 'status' to have type str, but got {type(body['status']).__name__}: {body['status']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'totalAmount' in body, f"Expected field 'totalAmount' in response JSON for type check, but it was missing."
    assert isinstance(body['totalAmount'], float), f"Expected field 'totalAmount' to have type float, but got {type(body['totalAmount']).__name__}: {body['totalAmount']!r}"
