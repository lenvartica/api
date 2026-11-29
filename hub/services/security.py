"""Bounded, DNS-pinned HTTPS for administrator-approved webhook destinations."""
import http.client,ipaddress,socket,ssl
from urllib.parse import urlsplit
from django.conf import settings

class DestinationError(ValueError): pass

def destination(url):
    p=urlsplit(url)
    if p.scheme!='https' or not p.hostname or p.username or p.password or p.fragment or p.port not in (None,443):
        raise DestinationError('Only HTTPS port 443 without credentials or fragments is allowed')
    if p.query: raise DestinationError('Webhook URLs cannot contain query strings')
    hosts=getattr(settings,'WEBHOOK_ALLOWED_HOSTS',[])
    if p.hostname.lower() not in hosts: raise DestinationError('Destination host is not administrator-allowlisted')
    try: addresses={v[4][0] for v in socket.getaddrinfo(p.hostname,443,type=socket.SOCK_STREAM)}
    except socket.gaierror: raise DestinationError('Destination DNS failed')
    if not addresses or any(not ipaddress.ip_address(ip).is_global for ip in addresses):
        raise DestinationError('Non-public destination blocked')
    return p,sorted(addresses)[0]

class PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self,host,ip):
        super().__init__(host,443,timeout=8,context=ssl.create_default_context());self.ip=ip
    def connect(self):
        sock=socket.create_connection((self.ip,443),self.timeout)
        try: self.sock=self._context.wrap_socket(sock,server_hostname=self.host)
        except Exception:
            sock.close();raise

def post_json(url,body,headers):
    parsed,ip=destination(url)
    connection=PinnedHTTPS(parsed.hostname,ip)
    try:
        connection.request('POST',parsed.path or '/',body=body,headers=headers)
        response=connection.getresponse();code=response.status
        response.read(4096)
        # Redirects are never followed, including redirects to other allowed hosts.
        return code
    finally: connection.close()
