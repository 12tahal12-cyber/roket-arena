import asyncio, json, os, re, secrets
from pathlib import Path
from aiohttp import web, WSMsgType

ROOT=Path(__file__).parent
rooms={}
MODES={'classic','basket','heat','drop'}
META={'n','md','cl','w','a','d','r','gm','arena'}
HOST={'ro','st','sc','tl','cd','ot','ke','gn','gm','arena','fx','sk','tiles','b'}

def clean_meta(p):
    p=p if isinstance(p,dict) else {}
    out={k:v for k,v in p.items() if k in META and isinstance(v,(str,int,float,bool))}
    out['n']=str(out.get('n','Oyuncu'))[:12]
    out['r']=1
    if out.get('gm') not in MODES: out['gm']='classic'
    return out

async def snapshot(room):
    data={'type':'snapshot','peers':[{'id':i,'presence':p['presence']} for i,p in room['players'].items()]}
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    await asyncio.gather(*(p['ws'].send_str(payload) for p in list(room['players'].values()) if not p['ws'].closed),return_exceptions=True)

async def ticker(app):
    while True:
        await asyncio.sleep(.05)
        dirty=[room for room in rooms.values() if room['dirty']]
        for room in dirty: room['dirty']=False
        await asyncio.gather(*(snapshot(room) for room in dirty),return_exceptions=True)

async def lifecycle(app):
    task=asyncio.create_task(ticker(app)); yield; task.cancel()
    await asyncio.gather(task,return_exceptions=True)

async def socket_handler(request):
    ws=web.WebSocketResponse(heartbeat=15,max_msg_size=8192);await ws.prepare(request)
    code=None;pid=None;room=None
    async def error(message): await ws.send_json({'type':'error','message':message})
    try:
        async for message in ws:
            if message.type!=WSMsgType.TEXT: continue
            try: m=json.loads(message.data)
            except (ValueError,TypeError): continue
            if not isinstance(m,dict): continue
            typ=m.get('type')
            if pid is None:
                if typ not in ('create','join'): continue
                c=m.get('code','')
                if not isinstance(c,str) or not re.fullmatch('[a-z0-9]{1,12}',c): await error('Geçersiz oda kodu.');continue
                if typ=='create':
                    if c in rooms: await error('Bu kod kullanımda. Başka kod seç.');continue
                    if len(rooms)>=200: await error('Sunucu dolu.');continue
                    rooms[c]={'players':{},'host':None,'started':False,'dirty':True,'seq':0}
                elif c not in rooms: await error('Oda bulunamadı.');continue
                r=rooms[c]
                if r['started']: await error('Bu maç zaten başladı.');continue
                if len(r['players'])>=6: await error('Oda dolu (6/6).');continue
                code=c;room=r;room['seq']+=1;pid=f"{room['seq']:08d}-{secrets.token_hex(4)}"
                if room['host'] is None: room['host']=pid
                room['players'][pid]={'ws':ws,'presence':clean_meta(m.get('presence'))}
                await ws.send_json({'type':'joined','id':pid,'code':code});room['dirty']=True
                continue
            if typ!='presence' or not room or pid not in room['players']:continue
            p=m.get('presence');current=room['players'][pid]['presence']
            if not isinstance(p,dict):continue
            if 'ro' in p and pid==room['host'] and not room['started']:
                roster=p['ro'];expected=sorted(room['players'])
                if roster!=expected or len(expected)<2: await error('Oyuncu listesi değişti.');continue
                room['started']=True;current['ro']=expected
            if not room['started']:continue
            if isinstance(p.get('c'),list) and len(p['c'])==10 and all(isinstance(v,(int,float)) and abs(v)<=100000 for v in p['c']):current['c']=p['c']
            if pid==room['host']:
                for k,v in p.items():
                    if k in HOST-{'ro'}:current[k]=v
            room['dirty']=True
    finally:
        if room and pid in room['players']:
            room['players'].pop(pid,None)
            if pid==room['host']:
                rooms.pop(code,None)
                for player in list(room['players'].values()):
                    try: await player['ws'].send_json({'type':'closed','message':'Oda sahibi ayrıldı.'});await player['ws'].close()
                    except Exception:pass
            elif not room['players']:rooms.pop(code,None)
            else:room['dirty']=True
    return ws

async def index(request):return web.FileResponse(ROOT/'index.html')
async def health(request):return web.json_response({'ok':True,'rooms':len(rooms)})
app=web.Application();app.router.add_get('/',index);app.router.add_get('/ws',socket_handler);app.router.add_get('/health',health);app.cleanup_ctx.append(lifecycle)
if __name__=='__main__':web.run_app(app,host='0.0.0.0',port=int(os.environ.get('PORT','8000')))
