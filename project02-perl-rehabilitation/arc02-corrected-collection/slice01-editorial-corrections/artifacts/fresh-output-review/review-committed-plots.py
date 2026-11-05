from pathlib import Path
from io import BytesIO
from decimal import Decimal
import subprocess,hashlib,json,collections,datetime
import pypdf
from pypdf.generic import ContentStream,IndirectObject,DictionaryObject,ArrayObject,StreamObject,TextStringObject,ByteStringObject,NullObject,BooleanObject,NumberObject,FloatObject,NameObject
from PIL import Image,ImageChops
repo=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
base=Path(__file__).resolve().parent
old='b4cb930cf5adc44502db263fc4a874da07f08ec9'; new='e00afcb05ccf7e99cb60af0c48e9a27cf13543d4'
specs=[('Problems/10-Differential-Equations/002-diff-eq-2/diff2fig1.pdf',1352,1344),('Problems/10-Differential-Equations/002-diff-eq-2/diff2fig2.pdf',598,590),('Problems/10-Differential-Equations/003-diff-eq-3/diff3plots.pdf',1009,347)]
commands=[]
def digest(data):return hashlib.sha256(data).hexdigest()
def canonical(x,stack=()):
    if isinstance(x,IndirectObject):x=x.get_object()
    if isinstance(x,(DictionaryObject,ArrayObject,list,dict,tuple)):
        if id(x) in stack:raise AssertionError('Unexpected cyclic resource graph; must inspect explicitly')
        stack=stack+(id(x),)
    if isinstance(x,StreamObject):
        return {'stream_dictionary':{str(k):canonical(v,stack) for k,v in sorted(x.items()) if str(k) not in ('/Length','/Filter','/DecodeParms')},'decoded_bytes_sha256':digest(x.get_data()),'decoded_bytes_length':len(x.get_data())}
    if isinstance(x,(DictionaryObject,dict)):return {str(k):canonical(v,stack) for k,v in sorted(x.items())}
    if isinstance(x,(ArrayObject,list,tuple)):return [canonical(v,stack) for v in x]
    if isinstance(x,BooleanObject):return {'boolean':x.value}
    if isinstance(x,NullObject):return None
    if isinstance(x,(FloatObject,NumberObject,int,float,Decimal)):return {'number':str(Decimal(str(x)).normalize())}
    if isinstance(x,(ByteStringObject,bytes)):return {'bytes_hex':bytes(x).hex()}
    if isinstance(x,(TextStringObject,NameObject,str)):return {'text':str(x)}
    if x is None:return None
    raise AssertionError(('unhandled PDF value',type(x).__name__,repr(x)))
def run(argv):
    p=subprocess.run(argv,capture_output=True)
    commands.append({'argv':argv,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')})
    assert p.returncode==0,commands[-1]
    return p.stdout
results=[]
for path,count,title_index in specs:
    name=Path(path).stem; home=base/name;home.mkdir()
    originals=[]; parsed=[]
    for label,pin in [('before',old),('after',new)]:
        blob=run(['git','-C',str(repo),'show',pin+':'+path]); file=home/(label+'.pdf'); file.write_bytes(blob); originals.append(blob)
        reader=pypdf.PdfReader(BytesIO(blob));assert len(reader.pages)==1
        page=reader.pages[0]; ops=ContentStream(page.get_contents(),reader).operations
        parsed.append({'reader':reader,'page':page,'ops':ops,'canonical_ops':canonical(ops),'resources':canonical(page['/Resources'])})
        (home/(label+'-content-operations.json')).write_text(json.dumps(canonical(ops),indent=2)+'\n')
        (home/(label+'-resources.json')).write_text(json.dumps(canonical(page['/Resources']),indent=2)+'\n')
        (home/(label+'-metadata.json')).write_text(json.dumps(dict(reader.metadata),indent=2)+'\n')
        run(['pdftoppm','-f','1','-l','1','-singlefile','-r','144','-cropbox','-png',str(file),str(home/label)])
    first,last=parsed
    assert len(first['ops'])==len(last['ops'])==count
    changed=[i for i,(aa,bb) in enumerate(zip(first['canonical_ops'],last['canonical_ops'])) if aa!=bb]
    assert changed==[title_index],changed
    a_operands,a_code=first['ops'][title_index]; b_operands,b_code=last['ops'][title_index]
    assert a_code==b_code==b'Tj' and len(a_operands)==len(b_operands)==1
    oldtitle=str(a_operands[0]);newtitle=str(b_operands[0])
    assert oldtitle.count('1000y=0')==1 and newtitle==oldtitle.replace('1000y=0','10000y=0')
    assert first['resources']==last['resources']
    boxes={key:{'before':canonical(first['page'][key]),'after':canonical(last['page'][key])} for key in ['/MediaBox','/CropBox']}
    assert all(x['before']==x['after'] for x in boxes.values())
    assert list(first['page'].mediabox)==[0,0,612,792]
    metadata={}
    for key in ['/Author','/Creator','/CreationDate','/Title']:
        before=first['reader'].metadata.get(key);after=last['reader'].metadata.get(key);assert before==after,(path,key,before,after)
        metadata[key]={'before':before,'after':after}
    assert first['reader'].metadata['/Author']=='lhawe2'
    assert last['reader'].metadata['/ProblemariumOriginalProducer']==first['reader'].metadata['/Producer']
    axis=None
    if name=='diff3plots':
        before=first['ops'][222];after=last['ops'][222];assert before[1]==after[1]==b'Tj' and str(before[0][0])==str(after[0][0])=='-1000'
        axis={'index':222,'before':str(before[0][0]),'after':str(after[0][0]),'operator':before[1].decode()}
    im0=Image.open(home/'before.png').convert('RGB');im1=Image.open(home/'after.png').convert('RGB');assert im0.size==im1.size
    diff=ImageChops.difference(im0,im1);bbox=diff.getbbox();assert bbox is not None
    # Predeclare top48 pixels (=24pt at144dpi) as title strip; all lower pixels must be exactly equal.
    bottom=diff.crop((0,48,diff.width,diff.height));assert bottom.getbbox() is None,(name,bbox)
    mask=diff.point(lambda x:255 if x else 0);mask.save(home/'difference.png')
    changed_pixels=sum(1 for rgb in diff.getdata() if rgb!=(0,0,0))
    result={'path':path,'before_pin':old,'after_pin':new,'before_sha256':digest(originals[0]),'after_sha256':digest(originals[1]),'page_count':1,'boxes':boxes,'operation_count':count,'changed_operation_indices':changed,'title_before':oldtitle,'title_after':newtitle,'all_non_title_operations_identical':True,'complete_decoded_resource_graph_identical':True,'preserved_metadata':metadata,'original_producer':first['reader'].metadata['/Producer'],'retained_original_producer':last['reader'].metadata['/ProblemariumOriginalProducer'],'current_producer':last['reader'].metadata.get('/Producer'),'original_moddate':first['reader'].metadata.get('/ModDate'),'current_moddate':last['reader'].metadata.get('/ModDate'),'axis_tick':axis,'render_dpi':144,'render_cropbox':True,'render_size':im0.size,'diff_bbox_half_open':bbox,'changed_pixel_count':changed_pixels,'predeclared_title_strip_y_pixels':[0,48],'all_pixels_below_strip_identical':True}
    results.append(result)
    print(name,'changed operation',changed,'pixel bbox',bbox,'unchanged non-title/resource/box/attribution pass',flush=True)
(base/'phase1-results.json').write_text(json.dumps({'reviewer':'/root/project02_arc01_review','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pypdf':pypdf.__version__,'results':results},indent=2)+'\n')
(base/'phase1-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
