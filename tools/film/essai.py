# Sauvegarde de démo + serveur local, pour filmer ou photographier un écran (NZFONTS = polices Cinzel, NZSHOTS = sortie)
import sys,os,json
ROOT=os.environ.get('NZROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[0]))));OUT=os.environ.get('NZSHOTS','.')
sys.dont_write_bytecode=True
sys.path.insert(0,ROOT+'/tests')
import srv,contextlib,io
from playwright.sync_api import sync_playwright
import http.server;http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
srv.serve()
T=['Garen','Yasuo','Leona','Jinx','Brand']
VR={'Thresh':{'k':2,'s':13,'l':{'s':[13,14,-1],'e':['machine','machine',None],'n':'Lignée des machines'}},'Lux':{'k':0,'s':0},'Ahri':{'k':2,'s':3,'sh':1,'l':{'s':[3,97,16],'e':['feu','feu','machine'],'n':'Lignée du feu'}}}
def run(g=7,**k):
    log=[]
    for i in range(1,g):
        log.append({'c':T[i%5],'r':'V','t':'x','h':i,'sk':0})
        if i%3==0: log.append({'c':T[(i//3)%5],'r':'C','t':'x','h':i})
    log.reverse()
    r={'f2':1,'ev2':1,'n':3,'start':'x','team':T,'dead':[],'active':'Garen','wins':g-1,'losses':0,'caps':(g-1)//3,'camps':[10,20,30,40],'log':log,'build':{c:'AP' for c in T},'rerolls':2,'top1':0,'bon':{'bouclier':1},'pb':{},'skin':{'Garen':22,'Yasuo':57},'fz':{'Yasuo':1,'Brand':2},'ot':{},
     'ev':{'g':g,'k':'surp','st':0,'s':'voyageur','vo':['Thresh','Lux','Ahri'],'vr':VR,'vb':{'Thresh':'Tank','Lux':'AP','Ahri':'AP'}}}
    want={'Garen':3,'Yasuo':5,'Leona':0,'Jinx':2,'Brand':0}
    for c in T: r['pb'][c]=want[c]-sum(1 for l in log if l['c']==c and l['r']=='V')
    r.update(k);return r
