import json, urllib.request, sys, re
Q='''query($d:[String!]){
 holder(where:{tzdomain:{_in:$d}}){address tzdomain}
}'''
def gql(q,v):
    r=urllib.request.Request('https://data.objkt.com/v3/graphql',data=json.dumps({'query':q,'variables':v}).encode(),headers={'content-type':'application/json','user-agent':'curl/8.5.0'})
    return json.load(urllib.request.urlopen(r))
since=sys.argv[1] if len(sys.argv)>1 else '2026-12-22T05:00:00Z'
h=gql(Q,{'d':['juujuumama.tez','itanworld.tez']})['data']['holder']
addrs={x['address']:x['tzdomain'] for x in h}
addrs.setdefault('tz2VwRATqrekGYZMLKVshDwyhvV16RZH4rNT','juujuumama.tez'); addrs['tz1Vg5Hv7DHqJfPK7MjCjuC6WcViTMA6PQnD']='itanworld.tez'
E='''query($a:[String!],$since:timestamptz){
 event(where:{recipient_address:{_in:$a},timestamp:{_gte:$since},price:{_gt:"0"},marketplace_event_type:{_is_null:false}},order_by:{timestamp:asc}){
  timestamp marketplace_event_type price amount recipient_address
  token{name fa_contract token_id creators{holder{alias tzdomain twitter address}}}
 }}'''
ev=gql(E,{'a':list(addrs),'since':since})
if 'errors' in ev: print(ev['errors']); sys.exit(1)
import os
HJ=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','handles.json')))
rows=[]
for e in ev['data']['event']:
    if not re.search('buy|accept|settle|mint',e['marketplace_event_type'] or ''): continue
    t=e['token']; c=(t['creators'] or [{}])[0].get('holder') or {}
    rows.append(dict(time=e['timestamp'],wallet=addrs[e['recipient_address']],title=t['name'],artist=c.get('alias') or c.get('tzdomain') or c.get('address'),
      x=(HJ.get(c.get('alias') or '',{}).get('x')) or (c.get('twitter') or '').rstrip('/').split('/')[-1] or None,tez=(e['price'] or 0)/1e6,qty=e['amount'],
      link=f"https://objkt.com/tokens/{t['fa_contract']}/{t['token_id']}",type=e['marketplace_event_type']))
print(json.dumps({'wallets':addrs,'buys':rows},indent=1,ensure_ascii=False))
