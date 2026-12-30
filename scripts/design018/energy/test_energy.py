import unittest,tempfile,threading,urllib.request,urllib.error,json,subprocess,shutil
from pathlib import Path
from model import calculate
from server import create
EXAMPLE={"name":"Example","days":30,"solar_kwp":2,"sun_hours":4,"performance_factor":.75,"loads":[{"label":"Load","watts":500,"hours":3,"quantity":2}]}
class Tests(unittest.TestCase):
    def test_math(self):
        r=calculate(EXAMPLE);self.assertEqual(r["daily_kwh"],3);self.assertEqual(r["demand_kwh"],90);self.assertEqual(r["generation_kwh"],180);self.assertEqual(r["potential_overlap_upper_bound_kwh"],90);self.assertEqual(r["generation_demand_ratio"],2)
    def test_zero_and_invalid(self):
        zero={**EXAMPLE,"loads":[{"label":"Off","watts":0,"hours":0,"quantity":1}]}
        self.assertIsNone(calculate(zero)["generation_demand_ratio"])
        for bad in [{**EXAMPLE,"days":32},{**EXAMPLE,"performance_factor":1.1},{**EXAMPLE,"solar_kwp":float("nan")},{**EXAMPLE,"loads":[]},{**EXAMPLE,"days":True},{**EXAMPLE,"days":1.5}]:
            with self.assertRaises(ValueError):calculate(bad)
    def test_api_persistence(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/"db.sqlite3"
            def start():
                s=create(db,0);t=threading.Thread(target=s.serve_forever);t.start();return s,t
            def stop(s,t):s.shutdown();s.server_close();t.join()
            s,t=start()
            def req(path,method="GET",data=None,origin=True):
                url=f"http://127.0.0.1:{s.server_port}";headers={"Content-Type":"application/json"}
                if origin:headers["Origin"]=url
                q=urllib.request.Request(url+path,method=method,data=None if data is None else json.dumps(data).encode(),headers=headers)
                with urllib.request.urlopen(q,timeout=5) as r:return r.status,json.loads(r.read())
            try:
                with self.assertRaises(urllib.error.HTTPError) as e:req("/api/scenarios","POST",EXAMPLE,False)
                self.assertEqual(e.exception.code,403)
                code,r=req("/api/scenarios","POST",EXAMPLE);self.assertEqual(code,201);ident=r["id"];self.assertEqual(r["result"]["generation_kwh"],180)
                self.assertEqual(len(req("/api/scenarios")[1]),1)
                with self.assertRaises(urllib.error.HTTPError) as e:req("/api/scenarios","POST",{**EXAMPLE,"days":0})
                self.assertEqual(e.exception.code,400)
            finally:stop(s,t)
            s,t=start()
            try:
                self.assertEqual(req("/api/scenarios")[1][0]["id"],ident)
                self.assertTrue(req("/api/scenarios/"+ident,"DELETE")[1]["deleted"]);self.assertEqual(req("/api/scenarios")[1],[])
            finally:stop(s,t)
    def test_browser_calculation_parity(self):
        node=shutil.which("node")
        if not node:self.skipTest("Node unavailable; browser model parity requires Node")
        cases=[EXAMPLE,{**EXAMPLE,"solar_kwp":0},{**EXAMPLE,"loads":[{"label":"Zero","watts":0,"hours":0,"quantity":1}]},{**EXAMPLE,"days":31,"solar_kwp":.9,"sun_hours":2.3,"performance_factor":.77}]
        script="const m=require("+json.dumps(str(Path(__file__).with_name("app.js")))+");console.log(JSON.stringify("+json.dumps(cases)+".map(m.calculate)));"
        cooked=json.loads(subprocess.check_output([node,"-e",script],text=True))
        for x,y in zip(cases,cooked):
            p=calculate(x)
            for key in ("daily_kwh","demand_kwh","generation_kwh","potential_overlap_upper_bound_kwh","generation_demand_ratio"):
                if p[key] is None:self.assertIsNone(y[key])
                else:self.assertAlmostEqual(p[key],y[key],places=8)
if __name__=="__main__":unittest.main()
