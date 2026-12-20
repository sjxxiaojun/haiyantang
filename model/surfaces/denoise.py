import ctypes as ct,numpy as np,os,sys
base=os.path.dirname(os.path.abspath(__file__))
path=lambda x:os.path.join(base,x)
sys.path.append(path('../work/modules'));import oidn
device=oidn.NewDevice();oidn.CommitDevice(device)
lib=ct.CDLL(os.path.join(os.path.dirname(oidn.__file__),'lib.linux.x64/libOpenImageDenoise.so.1.4.3'))
lib.oidnSetFilter1b.argtypes=[ct.c_void_p,ct.c_char_p,ct.c_bool]

root=sys.argv[1]
data=np.load(root+'/input.npy')
H,W=data.shape[1:3]
imgs=dict(zip(('color','albedo','normal'),data))
imgs['output']=np.empty((H,W,3),np.float32)
bf=oidn.NewFilter(device,'RT')
for name,a in imgs.items():oidn.SetSharedFilterImage(bf,name,a,oidn.FORMAT_FLOAT3,W,H)
lib.oidnSetFilter1b(bf,b'hdr',True)
oidn.CommitFilter(bf);oidn.ExecuteFilter(bf)
if oidn.GetDeviceError(device):raise RuntimeError('Open Image Denoise')
oidn.ReleaseFilter(bf)

np.save(root+'/result.npy',imgs['output'])
