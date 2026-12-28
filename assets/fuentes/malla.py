"""Constructor glTF de VIDGEMSKILL. Unidades métricas, +Y arriba, +Z frontal."""
import json, math, struct
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

def quat(ang):
    return Rotation.from_euler('xyz',ang,degrees=True).as_quat().tolist()
def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def arr(x):
    return np.array(x,float)
def rings(r,k,closed=False):
    raw=[]
    for i in range(r if closed else r-1):
        for j in range(k):
            a=i*k+j
            b=i*k+(j+1)%k
            c=(b+k)%(r*k)
            d=(a+k)%(r*k)
            raw.extend([[a,d,c],[a,c,b]])
    return np.array(raw)
def cap(pts,f,k):
    # Dos tapas independientes, normales planas en lugar de sangrado en el borde.
    n=len(pts)
    bottom=pts[:k][::-1]; top=pts[-k:]
    more=np.concatenate((bottom,top))
    extra=[[h,h+i+1,h+i] for h in [n,n+k] for i in range(1,k-1)]
    return np.concatenate((pts,more)),np.concatenate((f,extra))

class Figura:
    def __init__(self,nombre,titulo,meta):
        self.json=dict(asset={'version':'2.0','generator':'TecMarcX · VIDGEMSKILL','copyright':'TecMarcX · CC BY 4.0'},scene=0,
            scenes=[dict(name=nombre,nodes=[0],extras=meta)],nodes=[],meshes=[],materials=[],
            accessors=[],bufferViews=[],animations=[dict(name=titulo,channels=[],samplers=[])])
        self.binary=bytearray()
        self.nombres={}
        self.mat={}
        self.primitivas={}
        self.reloj={}
        self.node(nombre,None)
    def material(self,id,color,rough=.64,metal=0,emite=None):
        c=arr(bytes_rgb(color))/255.
        c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
        obj=dict(name=id,pbrMetallicRoughness=dict(baseColorFactor=[*c.tolist(),1.],roughnessFactor=rough,metallicFactor=metal))
        if emite:obj['emissiveFactor']=emite
        self.mat[id]=len(self.json['materials'])
        self.json['materials'].append(obj)
    def datos(self,data,tipo,comp=5126,target=None,bounds=False):
        a=np.ascontiguousarray(data,dtype='<f4' if comp==5126 else '<u2')
        self.pad()
        obj={'buffer':0,'byteOffset':len(self.binary),'byteLength':a.nbytes}
        if target:obj['target']=target
        acc=dict(bufferView=len(self.json['bufferViews']),componentType=comp,type=tipo,count=len(a))
        if bounds:
            acc.update(min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist())
        self.json['bufferViews'].append(obj)
        self.json['accessors'].append(acc)
        self.binary.extend(a.tobytes())
        return len(self.json['accessors'])-1
    def pad(self):
        self.binary.extend(bytes(-len(self.binary)%4))
    def node(self,name,parent=0,pos=(0,0,0),rot=(0,0,0),scale=None,mesh=None,info=None):
        assert name not in self.nombres,name
        a=self.json['nodes']
        obj=dict(name=name)
        if any(pos):obj['translation']=list(pos)
        if any(rot):obj['rotation']=quat(rot)
        if scale is not None:obj['scale']=list(scale)
        if mesh is not None:obj['mesh']=mesh
        if info:obj['extras']=info
        idx=len(a)
        if parent is not None:a[parent].setdefault('children',[]).append(idx)
        self.nombres[name]=idx
        a.append(obj)
        return idx
    def malla(self,n,p,f,m,norm=None):
        p=np.array(p,dtype=float)
        f=np.asarray(f,int)
        assert len(p)<65536
        if norm is None:
            norm=np.zeros_like(p)
            a,b,c=p[f].transpose(1,0,2)
            vect=unit(np.cross(b-a,c-a))
            for i in range(3):np.add.at(norm,f[:,i],vect)
            norm=unit(norm)
        assert np.isfinite(norm).all() and np.min(np.linalg.norm(norm,axis=-1))>.95,n
        idx=self.datos(f.reshape(-1),'SCALAR',5123,34963)
        attrs={'POSITION':self.datos(p,'VEC3',target=34962,bounds=True),'NORMAL':self.datos(norm,'VEC3',target=34962)}
        self.json['meshes'].append(dict(name=n,primitives=[dict(attributes=attrs,indices=idx,material=self.mat[m])]))
        return len(self.json['meshes'])-1
    def esfera(self,n,g,pos,semis,m,r=(0,0,0),q=20):
        clave=(m,q)
        if clave not in self.primitivas:
            k=q
            t=np.arange(k)*math.tau/k
            a=np.linspace(-math.pi/2,math.pi/2,q//2+1)[1:-1,None]
            p=np.stack([np.cos(a)*np.cos(t),np.sin(a)*np.ones_like(t),np.cos(a)*np.sin(t)],axis=-1).reshape((-1,3))
            f=rings(len(a),k)
            h=len(p)
            bot=[[h,j,(j+1)%k] for j in range(k)]
            top=[[h+1,h-k+(j+1)%k,h-k+j] for j in range(k)]
            p=np.vstack([p,[0,-1,0],[0,1,0]])
            mesh=self.malla('volumen_'+m+str(q),p,np.vstack([f,bot,top]),m,p)
            self.primitivas[clave]=mesh
        return self.node(n,g,pos,r,semis,self.primitivas[clave])
    def perfil(self,n,g,pos,per,m,r=(0,0,0),k=24):
        # Tuplas y, radio horizontal, radio frontal opcional, centro z opcional
        per=np.array([(row[0],row[1],row[2] if len(row)>2 else row[1],row[3] if len(row)>3 else 0) for row in per])
        ang=np.arange(k)*math.tau/k
        pts=np.stack([per[:,1,None]*np.cos(ang),per[:,0,None]*np.ones_like(ang),per[:,2,None]*np.sin(ang)+per[:,3,None]],axis=-1).reshape((-1,3))
        f=rings(len(per),k)
        pts,f=cap(pts,f,k)
        return self.node(n,g,pos,r,mesh=self.malla(n,pts,f,m))
    def aro(self,n,g,pos,rad,grosor,m,r=(0,0,0),k=36,b=10):
        # Circunferencia en plano XY.
        a=(np.arange(k)*math.tau/k)[:,None]
        t=np.arange(b)*math.tau/b
        c=rad+grosor*np.cos(t)
        p=np.stack([np.cos(a)*c,np.sin(a)*c,grosor*np.sin(t)*np.ones_like(a)],axis=-1).reshape((-1,3))
        return self.node(n,g,pos,r,mesh=self.malla(n,p,rings(k,b,True),m))
    def camino(self,n,g,controles,m,pasos=12,k=10,flat=1.,ref=(0,0,1)):
        # Barrido de sección elíptica con transporte del marco a lo largo de una curva.
        seg=arr(controles)
        u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(seg[:,:3],axis=0),axis=1))]
        datos=PchipInterpolator(u,seg,axis=0)(np.linspace(0,u[-1],pasos))
        t=unit(np.gradient(datos[:,:3],axis=0))
        z=arr(ref); a=np.arange(k)[:,None]*math.tau/k
        p=[]
        for (x,y,d,rr),e in zip(datos,t):
            if abs(np.dot(z,e))>.998:z=arr([1,0,0]) if abs(e[0])<.8 else arr([0,1,0])
            w=unit(np.cross(e,z)); z=unit(np.cross(w,e))
            p.extend(arr([x,y,d])+rr*(np.cos(a)*w+flat*np.sin(a)*z))
        pts,f=cap(arr(p),rings(len(datos),k),k)
        return self.node(n,g,mesh=self.malla(n,pts,f,m))
    def anima(self,g,t,vals,prop='rotation'):
        ts=tuple(t)
        if ts not in self.reloj:self.reloj[ts]=self.datos(ts,'SCALAR',bounds=True)
        data=vals
        if prop=='rotation':
            data=arr([quat(v) for v in vals])
            for i in range(1,len(data)):
                if np.dot(data[i-1],data[i])<0:data[i]*=-1
        assert len(data)==len(t)
        a=self.json['animations'][0]
        a['channels'].append({'sampler':len(a['samplers']),'target':dict(node=g,path=prop)})
        a['samplers'].append(dict(input=self.reloj[ts],output=self.datos(data,'VEC4' if prop=='rotation' else 'VEC3'),interpolation='LINEAR'))
    def write(self,dest):
        self.pad()
        self.json['buffers']=[{'byteLength':len(self.binary)}]
        src=json.dumps(self.json,separators=(',',':'),ensure_ascii=False).encode()
        src+=b' '*(-len(src)%4)
        size=28+len(src)+len(self.binary)
        b=struct.pack('<4sIIII',b'glTF',2,size,len(src),0x4E4F534A)+src+struct.pack('<II',len(self.binary),0x004E4942)+self.binary
        Path(dest).write_bytes(b)
        print(Path(dest).name,len(b),len(self.nombres),'nodos',len(self.json['animations'][0]['channels']),'pistas')
def bytes_rgb(c):
    return list(bytes.fromhex(c.lstrip('#')))
def suave(t,marcas,datos):
    return PchipInterpolator(marcas,datos,axis=0)(t)
