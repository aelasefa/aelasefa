#!/usr/bin/env python3
"""Generate original profile cards; activity uses the public GitHub profile only."""
import datetime as dt
import html
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"cards"
OUT.mkdir(exist_ok=True)
W=900
P={
    "dark": dict(bg="#0d1117",panel="#161b22",border="#30363d",fg="#e6edf3",muted="#a1adba",cyan="#22d3ee",purple="#a78bfa",green="#3fb950",amber="#e3b341",levels=["#21262d","#0e4429","#006d32","#26a641","#39d353"]),
    "light": dict(bg="#ffffff",panel="#f6f8fa",border="#d0d7de",fg="#24292f",muted="#57606a",cyan="#087e98",purple="#6941c6",green="#1a7f37",amber="#946200",levels=["#ebedf0","#9be9a8","#40c463","#30a14e","#216e39"]),
}
SANS="system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif"
MONO="ui-monospace, SFMono-Regular, Consolas, Menlo, monospace"

def esc(t): return html.escape(str(t),quote=True)
def rect(x,y,w,h,fill,stroke=None,r=10,extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+f' {extra}/>'
def text(x,y,t,p,sz=15,color=None,bold=False,mono=False,anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{sz}" font-weight="{700 if bold else 400}" fill="{color or p["fg"]}" text-anchor="{anchor}">{esc(t)}</text>'
def section(title,command,p,h,body,label=""):
    header=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><defs><linearGradient id="g"><stop stop-color="{p["cyan"]}"/><stop offset="1" stop-color="{p["purple"]}"/></linearGradient></defs>'
    header+=rect(.5,.5,899,h-1,p["bg"],p["border"],15)+rect(12,1,876,3,"url(#g)",r=1)
    for x,c in [(28,"#ff5f57"),(47,"#febc2e"),(66,"#28c840")]: header+=f'<circle cx="{x}" cy="30" r="5" fill="{c}"/>'
    header+=text(87,35,"ayman@1337",p,13,p["green"],True,True)+text(190,35,":~$ "+command,p,13,p["muted"],False,True)
    if label:header+=text(870,35,label,p,12,p["muted"],False,True,"end")
    return header+body+"</svg>\n"
def tag(x,y,label,p,accent):
    wid=22+len(label)*7.7
    return rect(x,y,wid,27,p["panel"],accent,13)+text(x+11,y+18,label,p,12,p["fg"],False,True),wid
def hero(p):
    b=text(32,102,"Ayman Elasefar",p,43,p["fg"],True)+text(34,139,"Software Engineering Student | Backend · DevOps · DevSecOps",p,20,"url(#g)",True)
    b+=text(34,172,"I build reliable backend services and automate Linux and cloud infrastructure.",p,16,p["muted"])
    b+=text(34,196,"1337 School (42 Network) · Common Core completed.",p,16,p["muted"])
    x=34
    for i,t in enumerate(["AWS","Terraform","Ansible","Docker","Python","FastAPI","Linux"]):
        s,w=tag(x,215,t,p,[p["cyan"],p["purple"]][i%2]);b+=s;x+=w+8
    return section("Ayman Elasefar, software engineering student, backend, DevOps and DevSecOps","whoami",p,266,b,"MOROCCO")
def highlights(p):
    b=""
    stats=[("6 months",["Professional","backend & DevOps","experience"],p["cyan"]),("Level 12",["42 Intra","academic progress"],p["purple"]),("Completed",["1337 / 42","Common Core"],p["green"]),("PFE",["Seeking six-month","engineering placement"],p["amber"])]
    for i,(big,ls,c) in enumerate(stats):
        x=26+i*214;b+=rect(x,57,204,112,p["panel"],p["border"],10)+rect(x+1,58,202,4,c,r=2)
        b+=text(x+14,94,big,p,25,c,True)
        for j,s in enumerate(ls):b+=text(x+14,117+j*17,s,p,13,p["fg"])
    return section("Six months professional experience, Level 12, Common Core completed and seeking six-month PFE","cat highlights.txt",p,187,b)
def experience(p):
    rows=[
      ("Coditent","Backend & DevOps · six months","AWS EC2 deployment, infrastructure automation and monitoring.","FastAPI, PostgreSQL, CI/CD, Terraform, Ansible, Prometheus and Grafana."),
      ("1337 School (42 Network)","Software engineering · Common Core completed","Systems programming, C/C++, networking, concurrent programming and containers.","Projects: Webserv, Inception, Cub3D, Philosophers and more."),
      ("UM6P Explorer Program","Student entrepreneurship internship · Jun–Sep 2025","Worked in an entrepreneurial student track and presented the resulting project.","Developed collaboration, problem-solving and presentation skills."),
    ]
    b='<path d="M43 77V309" stroke="'+p["border"]+'" stroke-width="2"/>'
    for i,(name,role,l1,l2) in enumerate(rows):
        y=77+i*116;c=[p["cyan"],p["purple"],p["green"]][i]
        b+=f'<circle cx="43" cy="{y}" r="7" fill="{p["bg"]}" stroke="{c}" stroke-width="3"/>'
        b+=text(64,y+6,name,p,21,p["fg"],True)+text(64,y+31,role,p,15,c,True)
        b+=text(64,y+55,l1,p,14,p["muted"])+text(64,y+76,l2,p,14,p["muted"])
    return section("Experience: Coditent, 1337 School, UM6P Explorer Program","git log --career",p,412,b,"EXPERIENCE & EDUCATION")
def cloud(p):
    b=""
    blocks=[("AWS CLOUD",["EC2 · ECR","VPC / network isolation","Application deployment","Infrastructure monitoring"],p["amber"]),
            ("CONTAINER PLATFORMS",["Docker · Docker Compose","Nginx · MariaDB · WordPress","K3s / Kubernetes labs","Vagrant"],p["cyan"]),
            ("INFRA AUTOMATION",["Terraform","Ansible","GitHub Actions workflows","Linux administration"],p["purple"])]
    for i,(label,ls,c) in enumerate(blocks):
        x=26+i*286;b+=rect(x,57,276,166,p["panel"],p["border"],11)+rect(x+1,58,274,4,c,r=2)+text(x+15,86,label,p,14,c,True)
        for j,s in enumerate(ls):b+=text(x+15,112+j*23,"• "+s,p,14,p["fg"])
    return section("Cloud and platform experience with AWS, Docker, K3s and infrastructure automation","ls ~/infrastructure",p,239,b,"CLOUD + PLATFORM")
def toolbox(p):
    rows=[
      ("backend/",["Python","FastAPI","NestJS","REST APIs"]),
      ("data/",["PostgreSQL","SQL","Redis"]),
      ("infrastructure/",["AWS","Terraform","Ansible","Vagrant"]),
      ("containers/",["Docker","Compose","K3s labs","Nginx"]),
      ("delivery/",["GitHub Actions","Git","CI/CD"]),
      ("observability/",["Prometheus","Grafana","Node Exporter"]),
      ("systems/",["Linux","C","C++","Bash","Go basics","Networking"]),
      ("security-study/",["Vulnerability management","DevSecOps fundamentals"]),
      ("ai-projects/",["RAG","Local LLMs","Audio-to-report workflows"]),
    ]
    b=""
    for i,(name,ts) in enumerate(rows):
        y=62+i*39;c=[p["cyan"],p["purple"],p["green"],p["amber"]][i%4]
        b+=text(30,y+18,name,p,13,c,True,True);x=200
        for t in ts:
            s,w=tag(x,y,t,p,c);b+=s;x+=w+8
            if x>880: raise ValueError(f"Overflow in {name}: {x}")
    return section("Technical toolbox: backend, databases, infrastructure, containers, delivery, observability, systems, security study and applied AI","ls ~/toolbox",p,430,b,"CORE TOOLS + LEARNING")
class Graph(HTMLParser):
    def __init__(self): super().__init__();self.cells={};self.tooltips={};self.tip=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="td" and "data-date" in a and "data-level" in a:self.cells[a["id"]]=(dt.date.fromisoformat(a["data-date"]),int(a["data-level"]))
        if tag=="tool-tip" and a.get("for","").startswith("contribution-day-component-"):self.tip=a["for"];self.tooltips[self.tip]=""
    def handle_data(self,s):
        if self.tip:self.tooltips[self.tip]+=s
    def handle_endtag(self,tag):
        if tag=="tool-tip":self.tip=None
def github_graph():
    u="https://github.com/users/aelasefa/contributions"
    with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=25) as response:
        g=Graph();g.feed(response.read().decode())
    assert len(g.cells)>350,"Incomplete public GitHub calendar"
    out=[]
    for k,(day,level) in g.cells.items():
        tip=g.tooltips.get(k,"").strip()
        m=re.match(r"([0-9,]+) contributions?",tip,re.I)
        if m:count=int(m.group(1).replace(",",""))
        elif re.match(r"No contributions?",tip,re.I):count=0
        else: raise ValueError(f"Missing public count on {day}: {tip}")
        out.append((day,level,count))
    out.sort()
    assert len({d for d,_,_ in out})==len(out)
    return out
def streak(graph,p):
    total=sum(n for _,_,n in graph);active=sum(n>0 for _,_,n in graph);best=run=0
    prev=None
    for d,_,n in graph:
        run=(run+1 if prev and d-prev==dt.timedelta(days=1) else 1) if n else 0;best=max(best,run);prev=d
    current=0
    for idx,(d,_,n) in enumerate(reversed(graph)):
        if idx==0 and not n:continue
        if not n:break
        current+=1
    b=""
    for i,(v,label,c) in enumerate([(f"{total:,}","Public contributions",p["cyan"]),(str(active),"Active days",p["purple"]),(str(current)+"d","Current streak",p["green"]),(str(best)+"d","Longest streak",p["amber"])]):
        x=26+i*214;b+=rect(x,57,204,100,p["panel"],p["border"],10)
        b+=text(x+14,101,v,p,29,c,True)+text(x+14,132,label,p,13,p["muted"])
    b+=text(26,179,"Source: public GitHub contribution calendar · Last observed "+graph[-1][0].isoformat(),p,12,p["muted"])
    return section("Public GitHub contribution statistics","git activity --stats",p,197,b,"PUBLIC ACTIVITY")
def snake(graph,p):
    first=graph[0][0]; start=first-dt.timedelta(days=(first.weekday()+1)%7)
    step=15; x0=45;y0=73; cells=""
    for day,level,count in graph:
        delta=(day-start).days; col, row=divmod(delta,7);x=x0+col*step;y=y0+row*step
        cells+=f'<rect x="{x}" y="{y}" width="12" height="12" rx="2" fill="{p["levels"][min(4,level)]}"><title>{day.isoformat()}: {count} contributions</title></rect>'
    maxcol=(graph[-1][0]-start).days//7
    pts=[]
    for j in range(7):
        xs=range(maxcol+1) if j%2==0 else range(maxcol,-1,-1)
        for i in xs: pts.append(f"{x0+i*step+6},{y0+j*step+6}")
    path="M"+" L".join(pts)
    anim=""
    for i,r in enumerate([2.5,2.7,3.1,3.7]):
        anim+=f'<circle cx="0" cy="0" r="{r}" fill="{p["purple"]}" opacity="0"><set attributeName="opacity" to="{.5+i*.15}" begin="{i*.08}s" dur="indefinite"/><animateMotion path="{path}" dur="28s" begin="{i*.08}s" repeatCount="indefinite"/></circle>'
    b=cells+anim
    b+=text(45,192,"Public calendar · animated activity trail",p,12,p["muted"])
    for i,c in enumerate(p["levels"]):b+=rect(765+i*15,182,12,12,c,r=2)
    return section("Animated contribution calendar from public activity; each block represents its actual contribution level","git activity --calendar",p,211,b,"CONTRIBUTION GRAPH")
def main():
    graph=github_graph()
    for mode,p in P.items():
        for name,fn in [("hero",hero),("impact",highlights),("experience",experience),("clouds",cloud),("toolbox",toolbox)]:
            (OUT/f"{name}-{mode}.svg").write_text(fn(p),encoding="utf-8")
        (OUT/f"streak-{mode}.svg").write_text(streak(graph,p),encoding="utf-8")
        (OUT/f"snake-{mode}.svg").write_text(snake(graph,p),encoding="utf-8")
    print(f"Public contribution calendar: {len(graph)} days; last {graph[-1][0]}; {sum(n for _,_,n in graph)} contributions.")
if __name__=="__main__":main()
