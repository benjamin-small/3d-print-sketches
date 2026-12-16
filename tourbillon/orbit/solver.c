#include <mujoco/mujoco.h>
#include <math.h>
#include <stdio.h>
// Piecewise tangential tooth force, returning zero while faces are apart.
static double mesh(double x,double speed,double lash) {
 if(x>0)return fmax(0,1e5*x+25*speed);
 if(x< -lash)return fmin(0,1e5*(x+lash)+25*speed);
 return 0;
}
// Angular coordinates are radians. Return samples and de-duplicated contacts.
int solve(const mjModel *m, mjData *d, const double *torque, double wind, double drive, double g, double seconds, int stride, double *frames, double *hits, double *out) {
 double dt=m->opt.timestep, deg=180/M_PI, last=0, peak=0, overlap=0, error=0, lever=0;
 double lash=out[5], transfer=0, driver=0, v=0, w=0, sep=0;
 if(lash>0)d->eq_active[0]=0;
 int prev=-1, side=0, k=0, nf=0;
 for(int i=0;i<(int)round(seconds/dt);i++) {
  double a=wind-(lash>0?driver:d->qpos[0]/drive)*deg;
  if(a<=0 || a>339)break;
  int j=(int)(a/2);
  d->qfrc_applied[0]=torque[j]+(torque[j+1]-torque[j])*(a*.5-j);
  if(lash>0){
   // Driver and compound angles are positive in their respective forward senses.
   double a1=.1008*driver-.0096*transfer;
   double a2=.0912*transfer-.0144*d->qpos[0];
   double a3=.00958*(g*d->qpos[0]+42/deg-d->qpos[1]);
   double f1=mesh(a1,.1008*w-.0096*v,lash);
   double f2=mesh(a2,.0912*v-.0144*d->qvel[0],lash);
   double f3=mesh(a3,.00958*(g*d->qvel[0]-d->qvel[1]),lash);
   sep=fmax(sep,-fmin(a1,fmin(a2,a3)));
   // Efficiency is already included in the tabulated drive.
   w+=dt*(d->qfrc_applied[0]*drive-.1008*f1-2*m->dof_frictionloss[1]*tanh(w/.002))/out[7];
   v+=dt*(.0096*f1-.0912*f2-m->dof_frictionloss[1]*tanh(v/.002))/out[6];
   driver+=dt*w;transfer+=dt*v;
   d->qfrc_applied[0]=.0144*f2-g*.00958*f3;
   d->qfrc_applied[1]=.00958*f3;
  }
  if (i%stride==0) {
   double *f=frames+5*nf++;
   for(int l=0;l<4;l++)f[l]=d->qpos[l]*deg;
   f[4]=a;
  }
  mj_step(m,d);
  error=fmax(error,fabs((d->qpos[1]-g*d->qpos[0])*deg-42));
  peak=fmax(peak,fabs(d->qpos[3])*deg);
  lever=fmax(lever,fabs(d->qpos[2])*deg);
  for(int b=0;b<d->ncon;b++){
   mjContact *c=d->contact+b;
   int x=c->geom[0],y=c->geom[1];
   if(x>y){int t=x;x=y;y=t;}
   overlap=fmax(overlap,-c->dist*1000);
   if(x<15 && (y==15||y==17)){
    int s=y==17?1:-1;
    if(x!=prev || s!=side){
     if(k>=30000)return -2;
     hits[3*k]=last=i*dt; hits[3*k+1]=prev=x; hits[3*k+2]=side=s;
     k++;
    }
   }else if((x!=16&&x!=18)||y!=19)return -1;
  }
  if (i*dt-last>5 || lever>=8.5 || error>5)break;
 }
 out[0]=nf;out[1]=peak;out[2]=lever;out[3]=overlap;out[4]=error;out[8]=sep;
 return k;
}
