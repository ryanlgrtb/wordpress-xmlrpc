import xmlrpc.client

def build_multicall_request(calls: list[tuple[str, tuple]]):
    multicall_params = []
    
    for method, args in calls:
        multicall_params.append(
            {
                'methodName': method,
                'params': list(args)
            }
        )
    
    return xmlrpc.client.dumps(
        params = (multicall_params,),
        methodname = 'system.multicall',
        allow_none = True
    )

def parse_multicall_response(text: str):
    try:
        args, _ = xmlrpc.client.loads(text)
    except xmlrpc.client.Fault as ex:
        raise Exception(f'Multicall outer fault: {ex.faultCode} - {ex.faultString}')
    except Exception as ex:
        raise Exception(f'Failed to parse XML: {ex}\nResponse: {text[:500]}')
    
    if not args or not args[0]:
        return []
    
    parsed = []
    results = args[0]
    for item in results:
        if isinstance(item, dict) and 'faultCode' in item:
            fault = xmlrpc.client.Fault(item['faultCode'], item['faultString'])
            parsed.append(fault)
        else:
            parsed.append(item)
    
    return parsed
