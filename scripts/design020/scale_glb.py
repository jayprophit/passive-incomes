"""Set the GLB root's millimetre-to-metre conversion once and keep the binary chunk intact."""
from pathlib import Path
import json,struct,sys

def scale_file(p):
    b=p.read_bytes()
    magic,version,total,size,chunk=struct.unpack_from("<4sIII4s",b)
    assert (magic,version,total,chunk)==(b"glTF",2,len(b),b"JSON")
    doc=json.loads(b[20:20+size])
    for root in doc["scenes"][doc.get("scene",0)]["nodes"]:
        node=doc["nodes"][root]
        assert "matrix" not in node and node.get("scale",[1,1,1]) in ([1,1,1],[.001]*3)
        node["scale"]=[.001]*3
    j=json.dumps(doc,separators=(",",":")).encode()
    j+=b" "*(-len(j)%4)
    tail=b[20+size:]
    p.write_bytes(struct.pack("<4sIII4s",magic,version,20+len(j)+len(tail),len(j),chunk)+j+tail)

if __name__=="__main__":
    for file in Path(sys.argv[1]).glob("*.glb"):
        scale_file(file)
