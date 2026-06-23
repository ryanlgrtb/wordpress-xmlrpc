import httpx
import helper
import asyncio
import xmlrpc.client

class Client:
    endpoint = '/xmlrpc.php'
    
    def __init__(self, host: str, tls: bool = True):
        protocol = 'https' if tls else 'http'
        
        headers = {
            'user-agent': 'Mozilla/5.0',
            'content-type': 'text/xml'
        }
        
        self.tls = tls
        self.host = host
        self.client = httpx.AsyncClient(
            base_url = f'{protocol}://{host}',
            headers = headers
        )
    
    async def multicall(self, calls: list[tuple[str, tuple]]):
        payload = helper.build_multicall_request(calls)
        
        data = await self.client.post(
            self.endpoint,
            data = payload
        )
        
        if not data.is_success:
            raise Exception(f'HTTP {data.status_code}: {data.text[:200]}')
        
        return helper.parse_multicall_response(data.text)

    async def call(self, method: str, params: tuple = (), **kwargs):
        payload = xmlrpc.client.dumps(
            params = params,
            methodname = method,
            **kwargs
        )
        
        data = await self.client.post(
            self.endpoint,
            data = payload
        )
        
        if not data.is_success:
            raise Exception(f'HTTP {data.status_code}: {data.text[:200]}')
        
        try:
            args, callback = xmlrpc.client.loads(data.text)
        except xmlrpc.client.Fault as ex:
            raise Exception(
                f'XML-RPC Fault: {ex.faultCode} - {ex.faultString}'
            )
        
        return args, callback
