import json, os, sys, tempfile, threading, unittest, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        os.environ['APP_DB']=str(Path(self.tmp.name)/'api.db'); os.environ['APP_REQUIRE_AUTH']='0'; os.environ['APP_ENV']='development'
        import importlib, server
        importlib.reload(server); self.server=server
        self.httpd=ThreadingHTTPServer(('127.0.0.1',0), server.Handler)
        self.port=self.httpd.server_address[1]
        self.thread=threading.Thread(target=self.httpd.serve_forever,daemon=True); self.thread.start(); self.addCleanup(self.cleanup)
    def cleanup(self):
        self.httpd.shutdown(); self.httpd.server_close(); self.thread.join(timeout=2)
    def req(self,path,method='GET',data=None):
        body=json.dumps(data).encode() if data is not None else None
        r=urllib.request.Request(f'http://127.0.0.1:{self.port}{path}',data=body,method=method,headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(r,timeout=5) as res: return res.status, res.read().decode()
    def test_health_meta_static_and_export(self):
        st,body=self.req('/api/health'); self.assertEqual(st,200); self.assertEqual(json.loads(body)['ok'],True)
        st,body=self.req('/api/meta'); meta=json.loads(body); self.assertIn('tables',meta); self.assertTrue(meta['boundaries'])
        st,body=self.req('/'); self.assertIn('<html',body.lower())
        st,body=self.req('/api/export'); self.assertIsInstance(json.loads(body),dict)
        st,body=self.req('/api/audit'); self.assertIsInstance(json.loads(body),list)
    def test_create_record_summary_and_validation(self):
        st,body=self.req('/api/cost_stages','POST',{'stage':'Test stage','start_age':'20','end_age':'30','annual_cost':'1000','one_time_cost':'500'}); self.assertEqual(st,201)
        st,body=self.req('/api/ledger_events','POST',{'event_type':'Revenue','module':'platform','amount':'5000'}); self.assertEqual(st,201)
        st,body=self.req('/api/summary'); s=json.loads(body); self.assertEqual(s['cost_stages'],1); self.assertEqual(s['lifetime_cost_today'],10500.0); self.assertEqual(s['revenue_recorded'],5000.0)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.req('/api/ledger_events','POST',{'event_type':'Reward','module':'x','amount':'bad'})
        self.assertEqual(cm.exception.code,400)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.req('/api/audit_events','POST',{'action':'tamper'})
        self.assertEqual(cm.exception.code,403)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.req('/api/nope','POST',{'x':1})
        self.assertEqual(cm.exception.code,404)

    def test_import_preview_commit_validation_and_readonly(self):
        st,body=self.req('/api/import/preview','POST',{'table':'cost_stages','format':'json','rows':[{'stage':'Imported stage','start_age':'20','end_age':'30','annual_cost':'1000'}]})
        preview=json.loads(body); self.assertEqual(preview['valid'],1); self.assertTrue(preview['can_commit'])
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.req('/api/import/commit','POST',{'table':'cost_stages','format':'json','rows':[{'start_age':'20'}]})
        self.assertEqual(cm.exception.code,400)
        st,body=self.req('/api/import/commit','POST',{'table':'cost_stages','format':'csv','data':'stage,start_age,end_age,annual_cost,one_time_cost\nCSV stage,20,30,1000,500\n'})
        self.assertEqual(st,201); report=json.loads(body); self.assertEqual(report['imported'],1)
        st,body=self.req('/api/audit'); self.assertIn('IMPORT', body)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.req('/api/import/commit','POST',{'table':'audit_events','format':'json','rows':[{'action':'tamper'}]})
        self.assertEqual(cm.exception.code,403)


    def test_evidence_zip_manifest(self):
        import io, zipfile
        r=urllib.request.Request(f'http://127.0.0.1:{self.port}/api/evidence.zip')
        with urllib.request.urlopen(r,timeout=5) as res:
            self.assertEqual(res.status,200); payload=res.read()
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            names=set(z.namelist()); self.assertEqual(names, {'README.txt','manifest.json','summary.json','data.json','audit.csv'})
            manifest=json.loads(z.read('manifest.json')); data_raw=z.read('data.json')
            self.assertEqual(manifest['app_id'], self.server.APP_ID)
            import hashlib
            self.assertEqual(manifest['files']['data.json']['sha256'], hashlib.sha256(data_raw).hexdigest())
            self.assertIn('EXPORT', z.read('audit.csv').decode())

if __name__ == '__main__': unittest.main()
