import sys
def go(B,W,txt,btn,evo,html):
    s=open('/home/claude/nuzlol---arena/evo.js').read()
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
    i=s.index('function frame(W,H,z,pk)');j=s.index('// Cassures communes');F=s[i:j];G=F
    G=G.replace("const w=W/z,h=H/z,","const w=W/z,h=H/z-(pk==='leg'?%s:0),h0=H/z,"%(B/1.5),1).replace('viewBox="0 0 ${w} ${h}"','viewBox="0 0 ${w} ${h0}"',1).replace('d="M0 0H${w}V${h}H0z','d="M0 0H${w}V${h0}H0z',1).replace("${gem(w/2,h-20,13,17)}</svg>","${L?'':gem(w/2,h-20,13,17)}</svg>",1)
    assert G!=F and "h0=H/z" in G and G.count('h0')==3,G.count('h0');s=s.replace(F,G)
    y=1080-30-B;h=W*388/900
    R("await i.decode();const c=nv(1920,1080);c.getContext('2d').drawImage(i,0,0,1920,1080);","await i.decode();const c=nv(1920,1080),q=c.getContext('2d');q.drawImage(i,0,0,1920,1080);/* la pierre (image Gemini, tools/evolution/pierre.py), posée sur la barre du bas */const p=await charge('img/renc/legende-pierre.webp').catch(()=>null);if(p){q.shadowColor='rgba(0,0,0,.75)';q.shadowBlur=14;q.shadowOffsetY=4;q.drawImage(p,%g,%g,%g,%g);q.shadowColor='transparent'}"%(960-W/2,y-h/2,W,h))
    R("etoile(x,960,44,520,OR,t>=H?Math.exp(-(t-H)*2.6):0)","etoile(x,%g,%g,520,OR,t>=H?Math.exp(-(t-H)*2.6):0);if(t>H+1.2){const e=(t-H-1.2)%%4.5;etoile(x,%g,%g,%g,[150,190,255],.85*sm(0,.25,e)*(1-sm(.25,.9,e)))}"%(960,y,960-W*.035,y-h*.13,W*.42))
    open(evo,'w').write(s)
    t=open('/home/claude/nuzlol---arena/index.html').read();a=".efin{--u:var(--e)}";assert t.count(a)==1
    t=t.replace(a,a+".efin.leg{bottom:calc(%d*var(--e))}.efin.leg~.ecta{bottom:calc(%d*var(--e))}"%(txt,btn));open(html,'w').write(t)
go(18,240,118,112,'/tmp/t/gM.js','/tmp/t/gM.html')
go(50,370,172,140,'/tmp/t/gL.js','/tmp/t/gL.html')
