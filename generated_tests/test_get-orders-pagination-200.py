import requests

BASE_CASE = {'base_url': 'https://api.example.com', 'path': '/orders', 'method': 'GET', 'params': {'path': {}, 'query': {'page': 1, 'pageSize': 10}, 'headers': {}}, 'expected_status': 200}

def test_get_orders_pagination_200_pagination_metadata_check():
    case = BASE_CASE.copy()
    base_url = case['base_url']
    path = case['path']
    method = case['method']
    params = case.get('params', {})
    path_params = dict(params.get('path', {}))
    query_params = dict(params.get('query', {}))
    headers = dict(params.get('headers', {}))

    overrides = {'path': {}, 'query': {'page': 1, 'pageSize': 10}, 'headers': {}}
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
    assert 'items' in body, f"Expected field 'items' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'page' in body, f"Expected field 'page' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'pageSize' in body, f"Expected field 'pageSize' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert 'totalCount' in body, f"Expected field 'totalCount' in response JSON, but it was missing. Body keys: {list(body.keys()) if isinstance(body, dict) else type(body)}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'items' in body, f"Expected field 'items' in response JSON for type check, but it was missing."
    assert isinstance(body['items'], object), f"Expected field 'items' to have type list, but got {type(body['items']).__name__}: {body['items']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'page' in body, f"Expected field 'page' in response JSON for type check, but it was missing."
    assert isinstance(body['page'], int), f"Expected field 'page' to have type int, but got {type(body['page']).__name__}: {body['page']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'pageSize' in body, f"Expected field 'pageSize' in response JSON for type check, but it was missing."
    assert isinstance(body['pageSize'], int), f"Expected field 'pageSize' to have type int, but got {type(body['pageSize']).__name__}: {body['pageSize']!r}"
    assert body is not None, "Expected JSON body but got None or non-JSON response."
    assert 'totalCount' in body, f"Expected field 'totalCount' in response JSON for type check, but it was missing."
    assert isinstance(body['totalCount'], int), f"Expected field 'totalCount' to have type int, but got {type(body['totalCount']).__name__}: {body['totalCount']!r}"
