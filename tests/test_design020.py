"""Verify the actual Signal Harbour downloads, including their shared project format."""
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
import hashlib
import io
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from design020 import package

FILES=json.loads((ROOT/"products/evidence/batch-design020-manifest.json").read_bytes())["files"]


def archive(oid):
    matches=[ROOT/name for name in FILES if Path(name).parent.name==oid]
    if len(matches)!=1:
        raise ValueError(f"Expected one archive for {oid}")
    return zipfile.ZipFile(matches[0])


class SignalHarbour(unittest.TestCase):
    def test_members_and_sources(self):
        proof=json.loads((ROOT/"products/evidence/batch-design020-native-tests.json").read_bytes())
        self.assertEqual(proof["artifacts"],FILES)
        self.assertEqual({Path(name).parent.name for name in FILES},set(package.DEFINITIONS))
        for name,meta in FILES.items():
            oid=Path(name).parent.name
            data=(ROOT/name).read_bytes()
            self.assertEqual(meta["sha256"],hashlib.sha256(data).hexdigest())
            self.assertEqual(meta["bytes"],len(data))
            with archive(oid) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()),meta["member_count"])
                self.assertEqual(z.read("LICENSE.txt"),(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n"))
                manifest=json.loads(z.read("asset-manifest.json"))
                self.assertEqual(manifest["opportunity"],oid)
                self.assertEqual(set(z.namelist()),set(manifest["members"])|{"asset-manifest.json"})
                for member,record in manifest["members"].items():
                    path=PurePosixPath(member)
                    self.assertFalse(path.is_absolute() or ".." in path.parts or "\\" in member)
                    b=z.read(member)
                    self.assertEqual(record,dict(sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
                    if member.startswith("source/"):
                        self.assertEqual(b,(package.SRC/path.name).read_bytes())
                if oid=="OP-456":
                    for key,raw in package.collect("desk","Cue Desk").items():
                        self.assertEqual(z.read(key),raw)

    def test_packaged_desk(self):
        with archive("OP-456") as z, tempfile.TemporaryDirectory() as folder:
            z.extractall(folder)
            run=subprocess.run([sys.executable,"test_desk.py","-v"],cwd=folder,timeout=60,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertIn("Ran 5 tests",run.stderr)
            self.assertNotIn("skipped",run.stderr)

    def test_project_and_sound(self):
        with archive("OP-455") as boards, archive("OP-456") as desk, archive("OP-467") as sounds:
            project=boards.read("crossing.json")
            self.assertEqual(desk.read("sample.js"),b"const SAMPLE = "+project.strip()+b";\n")
            shots=json.loads(project)["shots"]
            self.assertEqual((len(shots),sum(s["frames"] for s in shots)),(6,456))
            for i,shot in enumerate(shots,1):
                self.assertIn(shot["cue"]+".wav",sounds.namelist())
                frame=f"frame-{i:02}"
                ET.fromstring(boards.read(frame+".svg"))
                self.assertEqual(struct.unpack_from(">II",boards.read(frame+".png"),16),(1280,720))
                self.assertIn(frame+".svg",boards.read("index.html").decode())
            bank=json.loads(sounds.read("bank.json"))["sounds"]
            self.assertEqual(len({row["pcm_sha256"] for row in bank}),12)
            for row in bank:
                with wave.open(io.BytesIO(sounds.read(row["file"])),"rb") as sound:
                    self.assertEqual(sound.getparams()[:4],(1,2,48000,row["frames"]))
                    data=sound.readframes(sound.getnframes())
                    self.assertEqual(hashlib.sha256(data).hexdigest(),row["pcm_sha256"])
                    samples=struct.unpack(f'<{row["frames"]}h',data)
                    self.assertEqual(max(map(abs,samples)),row["peak_pcm16"])
                    self.assertTrue(0<row["peak_pcm16"]<32767)
                    self.assertEqual((samples[0],samples[-1]),(0,0))

    def test_product_demo_template(self):
        with archive("OP-456") as z, tempfile.TemporaryDirectory() as folder:
            z.extractall(folder)
            script="const p=require('./app.js').plan(JSON.parse(require('fs').readFileSync(0))); console.log(p.runtime,p.frames)"
            result=subprocess.check_output(["node","-e",script],cwd=folder,timeout=20,
                                           input=(package.SRC/"product-demo.json").read_bytes())
            self.assertEqual(result.strip(),b"00:00:30:00 750")

    def test_mattes(self):
        with archive("OP-447") as z, tempfile.TemporaryDirectory() as folder:
            masks=json.loads(z.read("mattes.json"))
            self.assertEqual(len(masks),6)
            for name,m in masks.items():
                path=z.extract(name,folder)
                probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",path],timeout=20))
                self.assertEqual(len(probe["streams"]),1)
                video=probe["streams"][0]
                self.assertEqual((video["codec_name"],video["avg_frame_rate"],int(video["nb_frames"])),("h264","24/1",30))
                shape=(1080,1920) if "vertical" in name else (1920,1080)
                self.assertEqual((video["width"],video["height"]),shape)
                raw=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-xerror","-i",path,
                    "-vf",r"select=eq(n\,0)+eq(n\,14)+eq(n\,29)","-vsync","0","-pix_fmt","gray","-f","rawvideo","-"],timeout=45)
                area=shape[0]*shape[1]
                self.assertEqual(len(raw),area*3)
                for i,expected in enumerate(m["first_mid_last_mean"]):
                    self.assertAlmostEqual(sum(raw[i*area:(i+1)*area])/area,expected,delta=1)
                self.assertEqual(m["first_mid_last_mean"][::2],[0,255])

    def test_model_exports(self):
        with archive("OP-458") as z:
            dims=json.loads(z.read("dimensions.json"))
            imported=json.loads(z.read("blender-import.json"))
            self.assertEqual(len(dims),4)
            for name,model in dims.items():
                self.assertEqual(model["step_solid_count"],1)
                self.assertIn(b"ISO-10303-21",z.read(name+".step")[:32])
                self.assertGreater(package.mesh(z.read(name+".stl"))["triangles"],0)
                b=z.read(name+".glb")
                magic,version,total,size,kind=struct.unpack_from("<4sIII4s",b)
                self.assertEqual((magic,version,total,kind),(b"glTF",2,len(b),b"JSON"))
                obj=json.loads(b[20:20+size])
                for node in obj["scenes"][obj.get("scene",0)]["nodes"]:
                    self.assertEqual(obj["nodes"][node]["scale"],[.001]*3)
                self.assertEqual(model["coloured_parts"],imported[name]["imported_meshes"])
                for a,b in zip(model["bounds_mm"],imported[name]["blender_world_mm"]):
                    self.assertAlmostEqual(a,b,delta=.1)


if __name__=="__main__":
    unittest.main()
