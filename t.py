from gradio_client import Client
c=Client('Lightricks/LTX-2-3',verbose=False)
for k,v in c.view_api(return_format='dict')['named_endpoints'].items():print('API',k,[(p['parameter_name'],p['python_type']['type'][:60],p.get('parameter_default')) for p in v['parameters']],'->',[q['python_type']['type'][:50] for q in v['returns']])
