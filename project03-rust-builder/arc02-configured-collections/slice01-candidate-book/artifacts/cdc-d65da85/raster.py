from pathlib import Path
import subprocess,sys,json,hashlib
base=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
for label,folder in [('reference','reference-staged'),('rust','rust-staged')]:subprocess.run(['pdftoppm','-png','-r','60',str(base/folder/'archivenew/ArchiveNew.pdf'),str(out/label)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
a=sorted(out.glob('reference-*.png'));b=sorted(out.glob('rust-*.png'));assert len(a)==len(b)==6
result={'pages':6,'dpi':60,'same_engine':True,'all_encoded_png_bytes_equal':all(x.read_bytes()==y.read_bytes() for x,y in zip(a,b)),'rust_png_sha256':[hashlib.sha256(x.read_bytes()).hexdigest() for x in b]};assert result['all_encoded_png_bytes_equal'];(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
