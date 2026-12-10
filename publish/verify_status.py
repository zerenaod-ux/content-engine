"""Read-only Buffer verification; never creates, schedules, edits or deletes posts."""
import datetime,json,sys,unicodedata,re,math,urllib.error
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import ce_publisher as publisher

def canonical(text):
    return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',text).lower()).strip()

def main():
    report={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'read_only':True,'complete':False,'platforms':{},'saved':[],'timezone':publisher.CFG.get('timezone','America/Chicago'),'posting_slots':publisher.CFG.get('slots',{})}
    if not publisher.TOKEN:raise ValueError('Publishing credential is not configured')
    account=publisher.api('{account{organizations{id}}}')
    if account.get('errors'):raise ValueError('Buffer account read was refused')
    orgs=((account.get('data') or {}).get('account') or {}).get('organizations') or []
    if not orgs:raise ValueError('No accessible publishing organization')
    posts=[];complete=True
    query='query($i:PostsInput!,$after:String){posts(first:100,after:$after,input:$i){edges{node{id text channelId status dueAt}} pageInfo{hasNextPage endCursor}}}'
    for org in orgs:
        cursor=None
        for page in range(5):
            response=publisher.api(query,{'i':{'organizationId':org['id'],'filter':{'channelIds':list(publisher.CHANNELS.values())}},'after':cursor})
            if response.get('errors'):raise ValueError('Buffer post-status read was refused')
            connection=(response.get('data') or {}).get('posts')
            if not isinstance(connection,dict):raise ValueError('Buffer returned no usable post-status data')
            posts.extend(x['node'] for x in connection.get('edges',[]))
            info=connection.get('pageInfo') or {}
            if not info.get('hasNextPage'):break
            cursor=info.get('endCursor')
        else:complete=False
    index=json.loads(Path('data/scenes/review/index.json').read_text())
    state=json.loads(Path('publish/state.json').read_text()).get('done',{})
    for platform,channel in publisher.CHANNELS.items():
        own=[p for p in posts if p.get('channelId')==channel]
        report['platforms'][platform]={'returned_posts':len(own),'statuses':{s:sum(p.get('status')==s for p in own) for s in sorted({str(p.get('status')) for p in own})}}
    for item in index.get('items',[]):
        if item.get('folder')!='saved':continue
        entry={'tag':item['tag'],'title':item.get('title'),'platforms':{}}
        for platform,channel in publisher.CHANNELS.items():
            tracked=state.get(item['tag']+'/'+platform,{})
            matches=[p for p in posts if p.get('channelId')==channel and (p.get('id')==tracked.get('remote') or canonical((p.get('text') or '').split('\n')[0])==canonical(item.get('title','')))]
            entry['platforms'][platform]=[{'status':p.get('status'),'due':p.get('dueAt')} for p in matches] or [{'status':'not_found_in_buffer','prior_owner_skip':str(tracked.get('remote','')).startswith('SKIPPED')}]
        report['saved'].append(entry)
    # Metrics are optional: lack of analytics access must not break queue status.
    report['metrics']={'available':False,'platforms':{},'scope':'recent 20 published posts','note':'Views are supplied separately by the platform and may lag by about a day.'}
    try:
        metric_posts=[]
        query_metrics='query($i:PostsInput!){posts(first:20,input:$i){edges{node{id channelId metrics{type value unit} metricsUpdatedAt}}}}'
        for org in orgs:
            response=publisher.api(query_metrics,{'i':{'organizationId':org['id'],'filter':{'channelIds':list(publisher.CHANNELS.values()),'status':['sent']}}})
            if response.get('errors'):raise ValueError('Metrics not supplied by this connection')
            connection=(response.get('data') or {}).get('posts')
            if not isinstance(connection,dict):raise ValueError('No metric data')
            metric_posts.extend(x['node'] for x in connection.get('edges',[]))
        for platform,channel in publisher.CHANNELS.items():
            own=[x for x in metric_posts if x.get('channelId')==channel]
            values={'views':[],'reactions':[]};stamps=[]
            for post in own:
                if post.get('metricsUpdatedAt'):stamps.append(post['metricsUpdatedAt'])
                for metric in post.get('metrics') or []:
                    kind=metric.get('type')
                    if kind not in values:continue
                    try:value=float(metric.get('value'))
                    except (TypeError,ValueError):continue
                    if math.isfinite(value) and value>=0:values[kind].append(value)
            report['metrics']['platforms'][platform]={'views':sum(values['views']) if values['views'] else None,'reactions':sum(values['reactions']) if values['reactions'] else None,'reported_posts':len(own),'source_updated_at':min(stamps) if stamps else None}
        report['metrics']['available']=True
    except (ValueError,KeyError,TypeError,AttributeError,urllib.error.URLError,TimeoutError):
        report['metrics']['note']='View counts are not available from the connected source yet.'
    # 2026-12-09: why did a post fail? Optional, separate read so a schema refusal never breaks queue status.
    report['failure_reasons']={'available':False,'posts':[]}
    for field in ('error{message}','errorMessage','error'):
        try:
            q='query($i:PostsInput!){posts(first:50,input:$i){edges{node{id channelId text dueAt %s}}}}'%field
            got=[]
            for org in orgs:
                response=publisher.api(q,{'i':{'organizationId':org['id'],'filter':{'channelIds':list(publisher.CHANNELS.values()),'status':['error']}}})
                if response.get('errors'):raise ValueError(str(response['errors'])[:200])
                got.extend(x['node'] for x in ((response.get('data') or {}).get('posts') or {}).get('edges',[]))
            names={v:k for k,v in publisher.CHANNELS.items()}
            report['failure_reasons']={'available':True,'field':field,'posts':[{'platform':names.get(n.get('channelId'),n.get('channelId')),'title':(n.get('text') or '').split('\n')[0][:80],'due':n.get('dueAt'),'reason':n.get('error') if not isinstance(n.get('error'),dict) else n['error'].get('message'),'message':n.get('errorMessage')} for n in got]}
            break
        except (ValueError,KeyError,TypeError,AttributeError,urllib.error.URLError,TimeoutError) as e:
            report['failure_reasons']['last_refusal']=str(e)[:200]
    report['complete']=complete
    Path('publish-status-report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()


