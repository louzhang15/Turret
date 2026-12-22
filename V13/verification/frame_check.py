import numpy as np
from skfem import MeshTri,Basis,ElementVector,ElementTriP1,BilinearForm,asm,solve,condense
from skfem.helpers import sym_grad,trace,ddot
from pathlib import Path
tri=np.load(Path(__file__).with_name("assembly.npz"))["Frame_R"][:,:,[1,2,0]].astype(float)
tri[:,:,2]-=77
def thickness(y,z):
 h=np.zeros_like(y)
 for a,b,c in tri:
  u,v=b-a,c-a
  t=u[0]*v[1]-u[1]*v[0]
  if abs(t)<1e-9:continue
  j=(y>=min(a[0],b[0],c[0]))&(y<=max(a[0],b[0],c[0]))&(z>=min(a[1],b[1],c[1]))&(z<=max(a[1],b[1],c[1]))
  if not j.any():continue
  Y,Z=y[j]-a[0],z[j]-a[1]
  r=(Y*v[1]-Z*v[0])/t;s=(Z*u[0]-Y*u[1])/t
  h[j]+=np.where((r>=0)&(s>=0)&(r+s<=1),np.sign(t)*(a[2]+r*u[2]+s*v[2]),0)
 return h
for step in [1,.5,.3333333333333333]:
 mesh=MeshTri.init_tensor(np.linspace(-150,-67,round(83/step)+1),np.linspace(-197,-62,round(135/step)+1))
 def th(m):return thickness(*(m.p[:,m.t].mean(1)+np.array([[.000013],[.000007]])))
 w=th(mesh)
 mesh=mesh.remove_elements(np.where(w<.01)[0])
 w=th(mesh)
 basis=Basis(mesh,ElementVector(ElementTriP1()))
 E=1000.;nu=.35;mu=E/(2*(1+nu));la=E*nu/(1-nu**2)
 @BilinearForm
 def elastic(u,v,p):
  a,b=sym_grad(u),sym_grad(v)
  return p.h*(2*mu*ddot(a,b)+la*trace(a)*trace(b))
 K=asm(elastic,basis,h=w[:,None])
 y,z=mesh.p
 upper=(abs(y+90)<=10)&np.isclose(z,-88)
 lower=(abs(y+90)<=16)&np.isclose(z,-181)
 D=np.r_[basis.nodal_dofs[1,upper],basis.nodal_dofs[0,np.where(upper)[0][0]]]
 f=basis.zeros();f[basis.nodal_dofs[1,lower]]=-100/lower.sum()
 u=solve(*condense(K,f,D=D))
 eps=sym_grad(basis.interpolate(u))[:,:,:,0]
 xx,yy,xy=eps[0,0],eps[1,1],eps[0,1]
 sx=2*mu*xx+la*(xx+yy);sy=2*mu*yy+la*(xx+yy)
 vm=np.sqrt(sx*sx+sy*sy-sx*sy+3*(2*mu*xy)**2)
 yc,zc=mesh.p[:,mesh.t].mean(1)
 root=(yc<-111)&(zc<-75)&(zc>-180)
 print(step,len(w),round(w.sum()*step**2/2),round(f@u/100,5),round(vm[root].max(),3),round(np.percentile(vm[root],99),3),round(vm.max(),3),round((K@u)[D].sum(),3),flush=True)

