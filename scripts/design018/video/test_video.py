"""Synthetic silent video: actual HTTP import, trim to two formats, reload and delete."""
import tempfile,unittest,threading,subprocess,urllib.request,urllib.error,json,shutil,hashlib
from pathlib import Path
from server import create,probe

class Tests(unittest.TestCase):
    def test_real_clip_lifecycle(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);source=root/"synthetic.mp4"
            subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-f","lavfi","-i","testsrc2=size=320x180:rate=24","-t","3","-c:v","libx264","-pix_fmt","yuv420p","-threads","2",str(source)],check=True,capture_output=True,timeout=30)
            content=source.read_bytes();store=root/"projects"
            def start():
                s=create(store,0);t=threading.Thread(target=s.serve_forever);t.start();return s,t
            def stop(s,t):s.shutdown();s.server_close();t.join()
            s,t=start()
            def req(path,method="GET",data=None,origin=True,binary=False):
                url=f"http://127.0.0.1:{s.server_port}";h={}
                if origin:h["Origin"]=url
                if isinstance(data,bytes):h.update({"Content-Type":"application/octet-stream","X-File-Name":"synthetic.mp4"});body=data
                elif data is not None:h["Content-Type"]="application/json";body=json.dumps(data).encode()
                else:body=None
                with urllib.request.urlopen(urllib.request.Request(url+path,data=body,method=method,headers=h),timeout=110) as r:return r.status,r.read() if binary else json.loads(r.read())
            try:
                for raw,origin,code in [(content,False,403),(b"bad video bytes here",True,400)]:
                    with self.assertRaises(urllib.error.HTTPError) as e:req("/api/import","POST",raw,origin)
                    self.assertEqual(e.exception.code,code)
                code,p=req("/api/import","POST",content);self.assertEqual(code,201);ident=p["id"];self.assertAlmostEqual(p["duration"],3,places=2);self.assertEqual(req("/api/projects")[1][0]["id"],ident)
                self.assertEqual(hashlib.sha256((store/ident/"source.media").read_bytes()).hexdigest(),hashlib.sha256(content).hexdigest())
                with self.assertRaises(urllib.error.HTTPError) as e:req("/api/projects/"+ident+"/trim","POST",{"start":2,"end":1,"format":"mp4"})
                self.assertEqual(e.exception.code,400)
                for ext,codec in [("mp4","h264"),("webm","vp9")]:
                    code,p=req("/api/projects/"+ident+"/trim","POST",{"start":.5,"end":2,"format":ext});self.assertEqual(code,200)
                    raw=req("/api/projects/"+ident+"/download",binary=True)[1];out=root/("download."+ext);out.write_bytes(raw)
                    meta=probe(out);self.assertEqual(meta["codec"],codec);self.assertAlmostEqual(meta["duration"],1.5,delta=.15);self.assertEqual((meta["width"],meta["height"]),(320,180))
                    # Native decode of the exact HTTP download, not just metadata.
                    subprocess.run(["ffmpeg","-v","error","-nostdin","-i",str(out),"-f","null","-"],check=True,capture_output=True,timeout=30)
            finally:stop(s,t)
            s,t=start()
            try:
                self.assertEqual(req("/api/projects")[1][0]["export"]["format"],"webm")
                self.assertTrue(req("/api/projects/"+ident,"DELETE")[1]["deleted"]);self.assertEqual(req("/api/projects")[1],[]);self.assertFalse((store/ident).exists())
                with self.assertRaises(urllib.error.HTTPError) as e:req("/api/projects/"+ident+"/download",binary=True)
                self.assertEqual(e.exception.code,404)
            finally:stop(s,t)
if __name__=="__main__":unittest.main()
