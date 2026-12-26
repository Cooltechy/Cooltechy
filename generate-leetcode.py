"""Generate the profile's uniquely styled LeetCode dashboard from public stats."""
import json, math, sys, urllib.request, datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
QUERY='''query ($username:String!){matchedUser(username:$username){username submitStatsGlobal{acSubmissionNum{difficulty count}}}userContestRanking(username:$username){rating globalRanking totalParticipants topPercentage attendedContestsCount}userContestRankingHistory(username:$username){attended rating contest{startTime}}}'''
if len(sys.argv)>1:
    response=json.loads(Path(sys.argv[1]).read_text())
else:
    req=urllib.request.Request('https://leetcode.com/graphql',data=json.dumps({'query':QUERY,'variables':{'username':'techybuddy'}}).encode(),headers={'Content-Type':'application/json','Referer':'https://leetcode.com/u/techybuddy/','User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=30) as res: response=json.load(res)
data=response['data']; user=data['matchedUser']; rank=data['userContestRanking']; counts={q['difficulty']:q['count'] for q in user['submitStatsGlobal']['acSubmissionNum']}
assert user['username']=='techybuddy' and counts['All']==sum(counts[k] for k in ('Easy','Medium','Hard'))
hist=sorted((p['contest']['startTime'],p['rating']) for p in data['userContestRankingHistory'] if p['attended'])
assert len(hist)>1
W,H=1000,378
lo=math.floor(min(r for _,r in hist)/100)*100; hi=math.ceil(max(r for _,r in hist)/100)*100
if lo==hi:hi+=100
left,right,top,bottom=570,922,158,263
xx=lambda t:left+(right-left)*(t-hist[0][0])/(hist[-1][0]-hist[0][0])
yy=lambda r:bottom-(bottom-top)*(r-lo)/(hi-lo)
pts=' '.join(f'{xx(t):.1f},{yy(r):.1f}' for t,r in hist)
area=f'{left},{bottom} '+pts+f' {right},{bottom}'
date=lambda t:datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime('%b %Y')
parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="378" viewBox="0 0 1000 378" role="img"><title>LeetCode dashboard for techybuddy</title><defs><linearGradient id="g"><stop stop-color="#247bff"/><stop offset=".55" stop-color="#7868ff"/><stop offset="1" stop-color="#ff354f"/></linearGradient><pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#314363"/></pattern><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#247bff" stop-opacity=".3"/><stop offset="1" stop-color="#247bff" stop-opacity=".02"/></linearGradient></defs><style>text{font-family:Arial,DejaVu Sans,sans-serif;fill:#f3f6ff}.muted{fill:#aab6d0}.blue{fill:#75b4ff}.label{fill:#83b5ff;letter-spacing:1px;font-weight:bold}</style><rect width="1000" height="378" rx="24" fill="#070b16"/><rect width="1000" height="378" rx="24" fill="url(#d)" opacity=".55"/><text x="56" y="53" font-size="36" font-weight="700">My focus</text><g transform="translate(0 56)"><rect x="38" y="26" width="924" height="270" rx="20" fill="#0d172b" stroke="url(#g)" stroke-width="1.5"/>''']
def text(x,y,s,sz=19,cls='',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{weight}" class="{cls}" text-anchor="{anchor}">{s}</text>'
parts += [text(65,65,'LeetCode',32,weight=700),text(65,90,'@techybuddy',17,'blue'),text(935,65,'VIEW PROFILE ↗',15,'blue',700,'end'), '<line x1="500" y1="102" x2="500" y2="271" stroke="#273b60"/>',text(66,151,f"{counts['All']:,}",48,weight=700),text(67,174,'Problems solved',17,'muted')]
for x,k,c in [(67,'Easy','#35c7a2'),(210,'Medium','#f0ad4e'),(353,'Hard','#ff354f')]:
    parts.append(f'<rect x="{x}" y="201" width="118" height="54" rx="10" fill="#111e36" stroke="{c}" stroke-opacity=".75"/>')
    parts.append(text(x+12,222,k,14,'muted'))
    parts.append(text(x+12,245,f'{counts[k]:,}',22,weight=700))
parts += [text(527,108,'CONTEST RATING',14,'label'),text(526,143,str(round(rank['rating'])),34,weight=700),text(932,140,f"Top {rank['topPercentage']:.2f}%",21,'blue',700,'end')]
for v in range(lo,hi+1,100):
    y=yy(v);parts += [f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="#263858" stroke-width="1"/>',text(left-10,y+4,str(v),12,'muted',400,'end')]
parts.extend([f'<polygon points="{area}" fill="url(#area)"/>',f'<polyline points="{pts}" fill="none" stroke="#4a9aff" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>',f'<circle cx="{right}" cy="{yy(hist[-1][1]):.1f}" r="4.5" fill="#ff354f" stroke="#f3f6ff" stroke-width="1"/>',text(left,280,date(hist[0][0]),12,'muted'),text(right,280,date(hist[-1][0]),12,'muted',400,'end'),'</g></svg>'])
(ROOT/'assets'/'leetcode-dashboard.svg').write_text(''.join(parts),encoding='utf-8')
