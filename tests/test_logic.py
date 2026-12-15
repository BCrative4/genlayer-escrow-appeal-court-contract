# Offline mirror of the ledger and appeal window rules, 12 tests.
# Run: python3 tests/test_logic.py
APPEAL_WINDOW_SECONDS = 259200  # 3 days, mirrors the contract

class Court:
    def __init__(self):
        self.bal={}; self.cases={}; self.issued=0; self.locked=0; self.now=1000000
    def claim(self,w):
        e=self.bal.setdefault(w,{"free":0,"claimed":False})
        if e["claimed"]: return "ALREADY_CLAIMED"
        e["free"]+=1000; e["claimed"]=True; self.issued+=1000; return "OK"
    def open(self,w,cid,esc,bond):
        if cid in self.cases: return "DUPLICATE_CASE_REJECTED"
        if self.bal[w]["free"]<bond: return "INSUFFICIENT_BOND"
        self.bal[w]["free"]-=bond; self.locked+=bond
        self.cases[cid]={"opener":w,"escrow":esc,"bond":bond,"funded":0,"ev":[],"state":"OPEN","appeals":0,"provisional_at":0,"appeal_deadline":0,"waivers":[]}
        return "OK"
    def fund(self,w,cid):
        c=self.cases[cid]
        if c["funded"]: return "DOUBLE_FUNDING_REJECTED"
        self.bal[w]["free"]-=c["escrow"]; c["funded"]=c["escrow"]; c["funder"]=w; c["state"]="FUNDED"; self.locked+=c["escrow"]; return "OK"
    def evidence(self,cid,q):
        c=self.cases[cid]
        if q in c["ev"]: return "DUPLICATE_EVIDENCE_REJECTED"
        c["ev"].append(q); return "OK"
    def judge(self,cid):
        c=self.cases[cid]
        if c["state"]!="FUNDED": return "NOT_READY_TO_JUDGE"
        c["provisional_at"]=self.now; c["appeal_deadline"]=self.now+APPEAL_WINDOW_SECONDS
        c["waivers"]=[]; c["state"]="PROVISIONAL"; return "OK"
    def appeal(self,cid):
        c=self.cases[cid]
        if c["state"]!="PROVISIONAL": return "APPEAL_NOT_OPEN"
        if c["appeals"]>=1: return "APPEAL_ALREADY_USED"
        if self.now>=c["appeal_deadline"]: return "APPEAL_WINDOW_CLOSED"
        c["appeals"]=1; c["state"]="FINAL"; return "OK"
    def waive(self,w,cid):
        c=self.cases[cid]
        if c["state"]!="PROVISIONAL": return "WAIVE_NOT_OPEN"
        parties=[c["opener"],c.get("funder",c["opener"])]
        if w not in parties: return "ONLY_PARTIES_CAN_WAIVE"
        if w not in c["waivers"]: c["waivers"].append(w)
        return "APPEAL_WAIVED_BY_BOTH_PARTIES" if all(p in c["waivers"] for p in parties) else "APPEAL_WAIVED_WAITING_OTHER_PARTY"
    def finalise(self,cid,release):
        c=self.cases[cid]
        if c["state"] not in ("PROVISIONAL","FINAL"): return "NOT_FINALISABLE"
        if c["state"]=="PROVISIONAL":
            parties=[c["opener"],c.get("funder",c["opener"])]
            if not (all(p in c["waivers"] for p in parties) or self.now>=c["appeal_deadline"]):
                return "APPEAL_WINDOW_OPEN_FINALISE_REJECTED"
        winner=c["opener"] if release else c["funder"]
        self.bal[winner]["free"]+=c["funded"]
        self.bal[c["opener"] if release else c["funder"]]["free"]+=c["bond"]
        self.locked-=c["funded"]+c["bond"]; c["state"]="PAID_OUT"; return winner

def seeded():
    c=Court(); c.claim("a"); c.claim("b"); c.open("a","x",300,100); c.fund("b","x"); c.judge("x"); return c

def run():
    c=Court(); assert c.claim("a")=="OK"; assert c.claim("a")=="ALREADY_CLAIMED"
    assert c.open("a","x",300,100)=="OK"; assert c.open("a","x",1,1)=="DUPLICATE_CASE_REJECTED"
    assert c.fund("a","x")=="OK"; assert c.fund("a","x")=="DOUBLE_FUNDING_REJECTED"
    assert c.evidence("x","q1")=="OK"; assert c.evidence("x","q1")=="DUPLICATE_EVIDENCE_REJECTED"
    # 1. Finalise too early is rejected, state and locked funds unchanged.
    c1=seeded(); locked=c1.locked
    assert c1.finalise("x",True)=="APPEAL_WINDOW_OPEN_FINALISE_REJECTED"
    assert c1.cases["x"]["state"]=="PROVISIONAL" and c1.locked==locked
    # 2. One party waiving is not enough, both parties waiving allows payout.
    assert c1.waive("stranger","x")=="ONLY_PARTIES_CAN_WAIVE"
    assert c1.waive("a","x")=="APPEAL_WAIVED_WAITING_OTHER_PARTY"
    assert c1.finalise("x",True)=="APPEAL_WINDOW_OPEN_FINALISE_REJECTED"
    assert c1.waive("b","x")=="APPEAL_WAIVED_BY_BOTH_PARTIES"
    before=c1.bal["a"]["free"]; assert c1.finalise("x",True)=="a"
    assert c1.bal["a"]["free"]==before+400 and c1.cases["x"]["state"]=="PAID_OUT"
    # 3. Window expiry allows provisional finalise, appeal then closed.
    c2=seeded(); c2.now+=APPEAL_WINDOW_SECONDS
    assert c2.appeal("x")=="APPEAL_WINDOW_CLOSED"
    bb=c2.bal["b"]["free"]; assert c2.finalise("x",False)=="b"
    assert c2.bal["b"]["free"]==bb+400
    # 4. Appeal inside the window produces FINAL, finalise pays at once,
    #    and a second appeal is rejected.
    c3=seeded(); assert c3.appeal("x")=="OK"; assert c3.appeal("x")=="APPEAL_NOT_OPEN"
    assert c3.finalise("x",True)=="a" and c3.cases["x"]["state"]=="PAID_OUT"
    assert all(x.locked<=x.issued for x in (c,c1,c2,c3))
    print("12 tests passed")
if __name__=="__main__": run()
