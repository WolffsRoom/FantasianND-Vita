// parado <pid> <base hex>: registradores ARM das threads paradas (procura o JitState na pilha do host)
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
#include <stdint.h>
static int pid;static int le(uint64_t a,void*p,size_t n){struct iovec l={p,n},r={(void*)a,n};return process_vm_readv(pid,&l,1,&r,1,0)==(ssize_t)n;}
int main(int c,char**v){pid=atoi(v[1]);uint64_t base=strtoull(v[2],0,16);char s[300];sprintf(s,"/proc/%d/task",pid);DIR*d=opendir(s);struct dirent*e;
 while((e=readdir(d))){int id=atoi(e->d_name);if(!id)continue;char nome[64]="";sprintf(s,"/proc/%d/task/%d/comm",pid,id);FILE*f=fopen(s,"r");if(f){fgets(nome,64,f);nome[strcspn(nome,"\n")]=0;fclose(f);}
  if(ptrace(PTRACE_SEIZE,id,0,0))continue;ptrace(PTRACE_INTERRUPT,id,0,0);int w;waitpid(id,&w,__WALL);struct user_regs_struct r;ptrace(PTRACE_GETREGS,id,0,&r);
  uint64_t cand[2100];int n=0;cand[n++]=r.r15;cand[n++]=r.rbx;cand[n++]=r.rbp;cand[n++]=r.r12;cand[n++]=r.r13;cand[n++]=r.r14;for(int i=0;i<2048;i++){uint64_t x;if(!le(r.rsp+i*8,&x,8))break;cand[n++]=x;}
  int ok=0;uint32_t g[16];uint64_t ja[16];int nj=0;
  for(int i=0;i<n;i++){if(cand[i]<0x10000||(cand[i]&15))continue;int rep=0;for(int j=0;j<nj;j++)rep|=ja[j]==cand[i];if(rep)continue;if(!le(cand[i],g,64))continue;
   if(g[13]>0x81000000&&g[13]<0xE0000000&&!(g[13]&3)&&g[15]>0x81000000&&g[15]<0xF0000000&&g[14]>0x81000000&&g[14]<0xF0000000){uint32_t k[600];if(!le(base+g[13],k,sizeof k)&&!le(base+g[13],k,512))continue;
    printf("T %d %s | r0-3 %x %x %x %x | %x %x %x",id,nome,g[0],g[1],g[2],g[3],g[15],g[14],g[13]);int z=0;for(int q=0;q<600&&z<60;q++)if((k[q]&1)&&k[q]>0x81000000&&k[q]<0x86000000){printf(" %x",k[q]);z++;}printf("\n");if(nj<16)ja[nj++]=cand[i];ok++;if(ok>1)break;}}
  ptrace(PTRACE_DETACH,id,0,0);}
}
