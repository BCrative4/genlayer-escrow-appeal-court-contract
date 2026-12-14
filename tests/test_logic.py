# Offline mirror of the ledger rules, 8 tests. Run: python3 tests/test_logic.py
class Court:
    def __init__(self):
        self.bal={}; self.cases={}; self.issued=0; self.locked=0
    def claim(self,w):
        e=self.bal.setdefault(w,{"free":0,"claimed":False})
        if e["claimed"]: return "ALREADY_CLAIMED"
        e["free"]+=1000; e["claimed"]=True; self.issued+=1000; return "OK"
    def open(self,w,cid,esc,bond):
        if cid in self.cases: return "DUPLICATE_CASE_REJECTED"
        if self.bal[w]["free"]<bond: return "INSUFFICIENT_BOND"
        self.bal[w]["free"]-=bond; self.locked+=bond
        self.cases[cid]={"opener":w,"escrow":esc,"bond":bond,"funded":0,"ev":[],"state":"OPEN","appeals":0}
        return "OK"
    def fund(self,w,cid):
        c=self.cases[cid]
        if c["funded"]: return "DOUBLE_FUNDING_REJECTED"
        self.bal[w]["free"]-=c["escrow"]; c["funded"]=c["escrow"]; c["funder"]=w; self.locked+=c["escrow"]; return "OK"
    def evidence(self,cid,q):
        c=self.cases[cid]
        if q in c["ev"]: return "DUPLICATE_EVIDENCE_REJECTED"
        c["ev"].append(q); return "OK"
    def appeal(self,cid):
        c=self.cases[cid]
        if c["appeals"]>=1: return "APPEAL_ALREADY_USED"
        c["appeals"]=1; return "OK"
    def finalise(self,cid,release):
        c=self.cases[cid]
        winner=c["opener"] if release else c["funder"]
        self.bal[winner]["free"]+=c["funded"]
        self.bal[c["opener"] if release else c["funder"]]["free"]+=c["bond"]
        self.locked-=c["funded"]+c["bond"]; return winner

def run():
    c=Court(); assert c.claim("a")=="OK"; assert c.claim("a")=="ALREADY_CLAIMED"
    assert c.open("a","x",300,100)=="OK"; assert c.open("a","x",1,1)=="DUPLICATE_CASE_REJECTED"
    assert c.fund("a","x")=="OK"; assert c.fund("a","x")=="DOUBLE_FUNDING_REJECTED"
    assert c.evidence("x","q1")=="OK"; assert c.evidence("x","q1")=="DUPLICATE_EVIDENCE_REJECTED"
    assert c.appeal("x")=="OK"; assert c.appeal("x")=="APPEAL_ALREADY_USED"
    before=c.bal["a"]["free"]; c.finalise("x",True); assert c.bal["a"]["free"]==before+400
    c2=Court(); c2.claim("a"); c2.claim("b"); c2.open("a","y",300,100); c2.fund("b","y")
    bb=c2.bal["b"]["free"]; c2.finalise("y",False); assert c2.bal["b"]["free"]==bb+400
    assert c.locked<=c.issued and c2.locked<=c2.issued
    print("8 tests passed")
if __name__=="__main__": run()
