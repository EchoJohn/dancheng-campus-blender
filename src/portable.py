"""Single-file edition made of locally generated Blender previews. No network assets."""
from pathlib import Path
import sys,json,re,base64
root=next((Path(x).resolve() for x in sys.argv[1:] if not x.startswith('--')),Path(__file__).resolve().parent.parent)
dest=root/'双校区随身图册.html'
html=(root/'校园图册.html').read_text('utf8')
def uri(p):
    b=p.read_bytes()
    assert b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9'
    return 'data:image/jpeg;base64,'+base64.b64encode(b).decode('ascii')
a={str(n).zfill(2):uri(root/'thumbs'/('DC_%02d.jpg'%n)) for n in range(1,81)}
supp=re.findall(r"\{name:'([^']+)',w:\d+,h:\d+,desc:'",html)
assert len(supp)==8
details=[root/'教学区详图'/(s+'.jpg') for s in supp]
if all(p.is_file() for p in details):a.update({'d'+str(k):uri(p) for k,p in enumerate(details)})
else:
    assert '--early' in sys.argv
    html=html.replace('<button class="op" id="courts">','<button class="op" id="courts" hidden>')
def change(s,t):
    global html
    assert s in html,s
    html=html.replace(s,t)
html=re.sub('<div class="links">.*?</div>', '<div class="links">随身版 · 图像已内嵌</div>',html)
html=html.replace('<a class="op" id="bindPart" href="材质与构件.html" target="_blank" rel="noopener">构件材质 ↗</a>','')
html=html.replace(" if(by('bindPart'))by('bindPart').href='材质与构件.html#'+encodeURIComponent(v.name);","")
change('校园路两侧<i></i>建筑图册','校园路两侧<i></i>随身图册')
change('双校区建筑图册','双校区随身图册')
change('请允许本地页面使用 JavaScript 加载图册。也可以直接在 renders 文件夹中查看所有图片。','请允许本地页面使用 JavaScript 读取内嵌图像。')
change('href="renders/DC_01.png" target="_blank" rel="noopener">原图 <span id="dims"','href="#" download="DC_01.jpg">存图 <span hidden id="dims"')
change('id="openhd" href="renders/DC_01.png" target="_blank" rel="noopener">原图','id="openhd" href="#" download="校园.jpg">存图')
change("by('full').title='在新窗口查看 '+p.name+' · PNG';","by('full').title='保存随身版 JPEG 图像';by('full').download=p.id+'_'+p.name+'.jpg';")
change("by('openhd').href=source;","by('openhd').download=title.replaceAll('/','-')+'.jpg';by('openhd').href=source;")
change('正在读取大图…','读取内嵌图像…')
change('高清原图未找到，请检查 renders 目录','无法读取内嵌图片')
change("preview?'原图未找到，正在使用预览图':'请将“教学区详图”与图册放在同一目录'","'内嵌图片读取失败，请重新打开完整文件'")
change("function detailUrl(i){return '教学区详图/'+supplements[i].name+'.jpg'}","function detailUrl(i){return BUNDLE['d'+i]}")
change("function asset(id,full=false){return (full?'renders/DC_':'thumbs/DC_')+id+(full?'.png':'.jpg')}","const BUNDLE="+json.dumps(a,separators=(',',':'))+";\nfunction asset(id,full=false){return BUNDLE[id]}")
if 'd0' not in a:html=html.replace('</style>','#courts{display:none!important}</style>')
assert not re.search(r'\b(?:src|href)="(?!#|https?:|data:)[^"]+',html)
tmp=dest.with_suffix('.tmp')
tmp.write_text(html,'utf8');tmp.replace(dest)
print(dest,len(a),dest.stat().st_size)
