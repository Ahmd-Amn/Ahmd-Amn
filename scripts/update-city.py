import os,json,urllib.request,datetime as dt,html
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def render(days, demo=False):
    w= len(days); s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 390" role="img"><title>Crimson contribution city</title><rect width="1000" height="390" rx="16" fill="#141416"/>','<g font-family="monospace" fill="#fafafa"><text x="30" y="35" font-size="15" fill="#fb7185">04 / ACTIVITY LOG</text><text x="30" y="65" font-size="28" font-weight="bold">CRIMSON CITY</text>']
    total=sum(n for week in days for _,n in week); s.append(f'<text x="970" y="38" text-anchor="end" font-size="14">{ "DEMO DATA" if demo else str(total)+" CONTRIBUTIONS"}</text></g>')
    for i in range(70):
        s.append(f'<rect x="{(i*137)%940+30}" y="{80+(i*31)%70}" width="2" height="2" fill="#713344"/>')
    # two districts, each up to 27 weeks, seven rows; painter order back to front
    for district in range(2):
        subset=days[district*27:(district+1)*27]
        for r in range(7):
            for c,week in enumerate(subset):
                if r>=len(week) or week[r][0] is None: continue
                date,n=week[r]; x=95+c*30-r*8; y=145+district*115+r*8; h=0 if n==0 else min(58,8+int(n**.5*9)); top='#fb7185' if n>=10 else '#be3454'
                s.append(f'<g><title>{html.escape(date)}: {n} contributions</title><path d="M{x-13} {y}l13 -6 13 6 -13 6Z" fill="#38252e"/>')
                if h:
                    s.append(f'<path d="M{x-11} {y-h}l11 5v{h}l-11 -5Z" fill="#9f1239"/><path d="M{x} {y-h+5}l11 -5v{h}l-11 5Z" fill="#591d2d"/><path d="M{x-11} {y-h}l11 -5 11 5 -11 5Z" fill="{top}"/>')
                    for k in range(5,h-4,9):
                        s.append(f'<path d="M{x-8} {y-h+k}l3 1v3l-3 -1Z M{x+3} {y-h+k+3}l3 -1v3l-3 1Z" fill="#fda4af"/>')
                s.append('</g>')
    s.append('<g font-family="monospace" font-size="13" fill="#a1a1aa"><text x="30" y="350">Each plot = one day / taller buildings = more contributions</text><text x="30" y="372">Oldest district first · zero activity = empty land</text></g></svg>'); return ''.join(s)
def main():
    token=os.environ['PROFILE_TOKEN']; user=os.environ.get('PROFILE_USER','Ahmd-Amn'); query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount weekday}}}}}}'
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':user}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'crimson-city'})
    with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
    if data.get('errors'): raise RuntimeError(str(data['errors']))
    weeks=[]
    for week in data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']:
        slots=[(None,0)]*7
        for day in week['contributionDays']: slots[day['weekday']]=(day['date'],day['contributionCount'])
        weeks.append(slots)
    (root/'assets/contribution-city.svg').write_text(render(weeks))
if __name__=='__main__': main()
