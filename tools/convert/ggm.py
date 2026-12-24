import UnityPy,sys;sys.path.insert(0,'.')
e=UnityPy.load('/root/w/menu/b/data.unity3d');b=list(e.files.values())[0]
print({k:(len(v.objects) if hasattr(v,'objects') else None) for k,v in b.files.items()})
g=b.files['globalgamemanagers'];print([(o.path_id,o.type.name) for o in g.objects.values()]);print([x.path for x in g.externals])
n=UnityPy.load('/root/w/nh/Media/globalgamemanagers');h=list(n.files.values())[0];print([(o.path_id,o.type.name) for o in h.objects.values()])
