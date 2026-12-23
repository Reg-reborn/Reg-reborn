import json, urllib.request, os
from datetime import date, timedelta
from PIL import Image, ImageDraw, ImageFont
USER="Reg-reborn"; TOKEN=os.environ.get("GITHUB_TOKEN","")
def api(url):
    req=urllib.request.Request(url,headers={"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json","User-Agent":USER})
    return json.load(urllib.request.urlopen(req))
user=api(f"https://api.github.com/users/{USER}")
repos=api(f"https://api.github.com/users/{USER}/repos?per_page=100")
stars=sum(r["stargazers_count"] for r in repos)
# contributions via GraphQL
q={"query":"query{user(login:\"%s\"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}" % USER}
req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps(q).encode(),headers={"Authorization":f"Bearer {TOKEN}","User-Agent":USER})
cal=json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days={}
for w in cal["weeks"]:
    for d in w["contributionDays"]: days[date.fromisoformat(d["date"])]=d["contributionCount"]
total=cal["totalContributions"]
# streaks
sorted_days=sorted(days); longest=cur=0; run=0
for d in sorted_days:
    run=run+1 if days[d]>0 else 0; longest=max(longest,run)
today=date.today(); cur=0; d=today
while days.get(d,0)>0: cur+=1; d-=timedelta(days=1)
first=min([d for d in days if days[d]>0],default=today)
B="/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"; R="/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
def font(s,b=True):
    try: return ImageFont.truetype(B if b else R,s)
    except: return ImageFont.load_default()
BG=(13,17,23); FG=(255,255,255)
W,H=900,420
img=Image.new("RGB",(W,H),BG); dr=ImageDraw.Draw(img)
dr.text((40,30),"reg - reborn's GitHub Stats",font=font(34),fill=FG)
rows=[("Total Stars Earned:",str(stars)),("Total Commits (last year):",str(total)),("Total PRs:","0"),("Total Issues:","0"),("Contributed to (last year):","0")]
y=100
for k,v in rows:
    dr.text((40,y),k,font=font(28),fill=FG); dr.text((620,y),v,font=font(28),fill=FG); y+=58
dr.ellipse([730,150,850,270],outline=FG,width=5); dr.text((775,185),"C",font=font(48),fill=FG)
img.save("stats-black.png")
img=Image.new("RGB",(W,H),BG); dr=ImageDraw.Draw(img)
for cx,big,lab,sub in [(150,str(total),"Total Contributions",first.strftime("%b %d")+" - Present"),(450,str(cur),"Current Streak",today.strftime("%b %d")),(750,str(longest),"Longest Streak","")]:
    dr.text((cx-dr.textlength(big,font=font(56))/2,90),big,font=font(56),fill=FG)
    dr.text((cx-dr.textlength(lab,font=font(28))/2,190),lab,font=font(28),fill=FG)
    dr.text((cx-dr.textlength(sub,font=font(24))/2,240),sub,font=font(24),fill=FG)
dr.ellipse([405,75,495,165],outline=FG,width=5)
img.save("streak-black.png")
W,H=1400,520
img=Image.new("RGB",(W,H),BG); dr=ImageDraw.Draw(img)
title="Reg's Contribution Graph"
dr.text(((W-dr.textlength(title,font=font(34)))/2,26),title,font=font(34),fill=FG)
start=today-timedelta(days=364); series=[days.get(start+timedelta(days=i),0) for i in range(365)]
left,right,top,bottom=90,1300,110,440; ymax=max(22,max(series)+2)
for v in range(0,ymax+1,5):
    y=bottom-(v/ymax)*(bottom-top); dr.line([(left,y),(right,y)],fill=(48,54,61),width=1)
    dr.text((left-42,y-11),str(v),font=font(20,False),fill=FG)
months=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
for i in range(365):
    dt=start+timedelta(days=i)
    if dt.day==1:
        x=left+(i/364)*(right-left); lbl=months[dt.month-1]
        dr.text((x-dr.textlength(lbl,font=font(20,False))/2,bottom+14),lbl,font=font(20,False),fill=FG)
pts=[(left+(i/364)*(right-left),bottom-(v/ymax)*(bottom-top)) for i,v in enumerate(series)]
dr.polygon(pts+[(right,bottom),(left,bottom)],fill=(22,27,34))
dr.line(pts,fill=FG,width=3,joint="curve")
for (x,y),v in zip(pts,series):
    if v>0: dr.ellipse([x-5,y-5,x+5,y+5],fill=FG)
dr.line([(left,top),(left,bottom),(right,bottom)],fill=(139,148,158),width=2)
img.save("graph-black.png")
print("done",total,cur,longest)
