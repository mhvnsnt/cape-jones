import json,struct,sys
for p in sys.argv[1:]:
    b=open(p,'rb').read()
    l=struct.unpack('<I',b[12:16])[0]
    j=json.loads(b[20:20+l])
    sk=j.get('skins',[])
    print('==',p,len(b)//1e6,'MB')
    print(' gen',j['asset'].get('generator'),'ext',j.get('extensionsUsed'))
    print(' meshes',len(j.get('meshes',[])),'prims',sum(len(m['primitives']) for m in j.get('meshes',[])),'nodes',len(j['nodes']),'skins',len(sk),'joints',[len(s['joints']) for s in sk],'anims',len(j.get('animations',[])),'images',len(j.get('images',[])),'mats',len(j.get('materials',[])))
    for m in j.get('meshes',[]):
        for pr in m['primitives']:
            print('  mesh',m.get('name'),'attrs',list(pr['attributes']),'targets',len(pr.get('targets',[])), 'verts',j['accessors'][pr['attributes']['POSITION']]['count'])
    if sk: print(' jointnames',[j['nodes'][i].get('name') for i in sk[0]['joints']])
    for im in j.get('images',[]): print('  img',im.get('mimeType'),im.get('name'))
