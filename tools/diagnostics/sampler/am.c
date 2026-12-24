// am <pid> <hz> <saida>: amostra registradores ARM (JitState do dynarmic em r15 do host) de cada thread do Vita3K
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
#include <sys/ptrace.h>
#include <sys/wait.h>
#include <sys/user.h>
#include <sys/uio.h>
#include <unistd.h>
#include <time.h>
#include <stdint.h>
static int pid; static uint64_t base;
static int le(uint64_t a, void*p, size_t n){struct iovec l={p,n},r={(void*)a,n};return process_vm_readv(pid,&l,1,&r,1,0)==(ssize_t)n;}
int main(int c,char**v){pid=atoi(v[1]);int hz=atoi(v[2]);FILE*o=fopen(v[3],"w");char s[600];
 sprintf(s,"/proc/%d/maps",pid);FILE*m=fopen(s,"r");uint64_t ini=0,fim=0,mel=0;
 // base = inicio do bloco contiguo de mapeamentos com ~4 GB
 while(fgets(s,600,m)){uint64_t a,b;sscanf(s,"%lx-%lx",&a,&b);if(a!=fim){ini=a;}fim=b;if(fim-ini>=0xF0000000ull&&!mel){mel=ini;}}fclose(m);base=mel;fprintf(stderr,"base %lx\n",base);if(c>4)base=strtoull(v[4],0,16);
 struct timespec t0;clock_gettime(CLOCK_MONOTONIC,&t0);
 for(;;){sprintf(s,"/proc/%d/task",pid);DIR*d=opendir(s);if(!d)break;struct dirent*e;struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);double q=t.tv_sec-t0.tv_sec+(t.tv_nsec-t0.tv_nsec)/1e9;
  while((e=readdir(d))){int id=atoi(e->d_name);if(!id)continue;
   sprintf(s,"/proc/%d/task/%d/stat",pid,id);FILE*f=fopen(s,"r");if(!f)continue;char st=0;if(fgets(s,600,f)){char*p=strrchr(s,')');if(p)st=p[2];}fclose(f);if(st!='R')continue;
   if(ptrace(PTRACE_SEIZE,id,0,0))continue;ptrace(PTRACE_INTERRUPT,id,0,0);int w;if(waitpid(id,&w,__WALL)!=id){ptrace(PTRACE_DETACH,id,0,0);continue;}
   struct user_regs_struct r;ptrace(PTRACE_GETREGS,id,0,&r);uint32_t g[16];
   if(le(r.r15,g,64)&&g[13]>0x60000000&&g[13]<0xF0000000&&(g[14]>>28)>=6){uint32_t k[384];int n=le(base+(g[13]&~3u),k,sizeof k)?384:0;
    fprintf(o,"%.3f %d %x %x %x",q,id,g[15],g[14],g[13]);int z=0;for(int i=0;i<n&&z<40;i++)if((k[i]&1)&&k[i]>0x81000000&&k[i]<0x86000000){fprintf(o," %x",k[i]);z++;}fprintf(o,"\n");}
   ptrace(PTRACE_DETACH,id,0,0);}
  closedir(d);usleep(1000000/hz);}
 fclose(o);}
