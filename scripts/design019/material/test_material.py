import unittest,tempfile,threading,urllib.request,urllib.error,json,subprocess,shutil
from pathlib import Path
from model import calculate
from server import create
EX={"name":"Room","waste_pct":10,"pack_coverage_mm2":2_000_000,"areas":[{"label":"Floor","length_mm":4000,"width_mm":3000,"quantity":1,"deduction_mm2":0}]}
class Tests(unittest.TestCase):
    def test_exact_math(self):
        r=calculate(EX);self.assertEqual((r["net_mm2"],r["required_mm2"],r["packs"],r["ordered_mm2"]),(12000000,13200000,7,14000000))
        a={**EX,"waste_pct":0};self.assertEqual(calculate(a)["packs"],6)
        self.assertEqual(calculate({**a,"areas":[{**a["areas"][0],"deduction_mm2":12_000_000}]})["packs"],0)
        self.assertEqual(calculate({**a,"areas":[{**a["areas"][0],"deduction_mm2":1}]})["packs"],6)
        self.assertEqual(calculate({**a,"areas":[{**a["areas"][0],"length_mm":4001}]})["packs"],7)
    def test_bounds(self):
        for x in [{**EX,"waste_pct":51},{**EX,"pack_coverage_mm2":0},{**EX,"areas":[]},{**EX,"areas":[{**EX["areas"][0],"deduction_mm2":12_000_001}]},{**EX,"areas":[{**EX["areas"][0],"length_mm":True}]}]:
            with self.assertRaises(ValueError):calculate(x)
    def test_js_parity(self):
        node=shutil.which("node");self.assertIsNotNone(node)
        maxrow={"label":"Max","length_mm":100000,"width_mm":100000,"quantity":50,"deduction_mm2":0}
        cases=[EX,{**EX,"waste_pct":0},{**EX,"areas":[{**EX["areas"][0],"deduction_mm2":1}]},{**EX,"pack_coverage_mm2":1,"waste_pct":50,"areas":[maxrow]*50}]
        code="const m=require("+json.dumps(str(Path(__file__).with_name("app.js")))+");console.log(JSON.stringify("+json.dumps(cases)+".map(m.calculate)))"
        self.assertEqual(json.loads(subprocess.check_output([node,"-e",code],text=True)),[calculate(c) for c in cases])
    def test_http_restart(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/"local.sqlite3"
            def start():
                s=create(db,0);t=threading.Thread(target=s.serve_forever);t.start();return s,t
            def stop(s,t):s.shutdown();s.server_close();t.join()
            s,t=start()
            def req(path,method="GET",data=None,origin=True):
                url=f"http://127.0.0.1:{s.server_port}";headers={"Content-Type":"application/json"}
                if origin:headers["Origin"]=url
                with urllib.request.urlopen(urllib.request.Request(url+path,headers=headers,method=method,data=None if data is None else json.dumps(data).encode()),timeout=10) as r:return r.status,json.loads(r.read())
            try:
                with self.assertRaises(urllib.error.HTTPError) as error:req("/api/estimates","POST",EX,False)
                self.assertEqual(error.exception.code,403)
                code,r=req("/api/estimates","POST",EX);self.assertEqual(code,201);self.assertEqual(r["result"],calculate(EX));ident=r["id"]
                with self.assertRaises(urllib.error.HTTPError) as error:req("/api/estimates","POST",{**EX,"pack_coverage_mm2":0})
                self.assertEqual(error.exception.code,400)
            finally:stop(s,t)
            s,t=start()
            try:
                self.assertEqual(req("/api/estimates")[1],[{"id":ident,"input":EX}])
                self.assertTrue(req("/api/estimates/"+ident,"DELETE")[1]["deleted"]);self.assertEqual(req("/api/estimates")[1],[])
            finally:stop(s,t)
if __name__=="__main__":unittest.main()
