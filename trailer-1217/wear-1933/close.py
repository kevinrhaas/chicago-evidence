import json,subprocess,sys,math
ctl,name=sys.argv[1],sys.argv[2]; K=float(__import__("os").environ.get("NEAR","4.5")); ce,cn=float(sys.argv[3]),float(sys.argv[4])
r=subprocess.run(['./j.py',ctl,json.dumps({"type":"eval","js":f"const arr=[...(api.crowd.near({ce},{cn},120)??[])]; return arr.map(p=>[p.key??p.person,p.e,p.n,p.heading??0])"})],capture_output=True,text=True).stdout
ppl=json.loads(r)
# pick groups: up to 6 people spread apart
picked=[]
for k,e,n,h in ppl:
    if all(math.hypot(e-pe,n-pn)>15 for _,pe,pn,_ in picked): picked.append((k,e,n,h))
    if len(picked)>=6: break
poses=[]
for k,e,n,h in picked:
    # camera 5.5 m in front of the person (along their heading), looking back at them
    d=math.hypot(ce-e,cn-n) or 1; ce2=e+K*(ce-e)/d; cn2=n+K*(cn-n)/d
    yaw=(math.degrees(math.atan2(e-ce2,n-cn2))+360)%360
    poses.append({"e":round(ce2,2),"n":round(cn2,2),"alt":1.6,"yaw":round(yaw,1),"pitch":-7})
print(json.dumps(poses))
