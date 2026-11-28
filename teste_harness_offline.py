import sys, types, runpy, pathlib, os, unittest
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(root)); os.chdir(root); os.environ.pop('GOOGLE_WEATHER_API_KEY',None)
def mod(n, **attrs):
 m=types.ModuleType(n); m.__dict__.update(attrs); sys.modules[n]=m
 if '.' in n:
  parent, child=n.rsplit('.',1)
  if parent not in sys.modules: mod(parent)
  setattr(sys.modules[parent],child,m)
 return m
class HttpError(Exception):
 def __init__(self,resp,content,*a,**k): self.resp=resp; self.content=content; super().__init__('HTTP simulated')
class RefreshError(Exception): pass
def forbidden(*a,**k): raise AssertionError('External operation forbidden')
class MCPServer:
 def __init__(self,name): self.name=name; self.tools=[]
 def tool(self):
  def dec(f): self.tools.append(f.__name__); return f
  return dec
 def run(self,*a,**k): forbidden()
mod('mcp.server.mcpserver',MCPServer=MCPServer,Image=type("Image",(),{"__init__":lambda self,**kw: self.__dict__.update(kw)}))
mod('google.auth.transport.requests',Request=forbidden)
mod('google.auth.exceptions',RefreshError=RefreshError)
mod('google.oauth2.credentials',Credentials=types.SimpleNamespace(from_authorized_user_file=forbidden))
mod('googleapiclient.discovery',build=forbidden)
mod('googleapiclient.errors',HttpError=HttpError)
with patch('socket.create_connection',side_effect=AssertionError('Network forbidden')),patch('requests.sessions.Session.request',side_effect=AssertionError('Network forbidden')):
 import daprair as d
 assert len(d.mcp.tools)==14
 print('14 registros MCP (decorador simulado)')
 import agendamento as ag
 ag.executar_testes()
 import teste_seguranca, teste_idempotencia
 teste_seguranca.executar_testes()
 for i in [1,2,3]: teste_idempotencia.executar_cenario(i)
 import teste_regressao_v1
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(teste_regressao_v1))
 if not result.wasSuccessful(): sys.exit(1)
