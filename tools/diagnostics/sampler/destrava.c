// destrava <pid> <base hex> <lr hex de sceGxmNotificationWait>: corrige no Vita3K a notificacao perdida de sceGxmMidSceneFlush (valor antigo gravado por cima do novo)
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

int main(int c,char**v){pid=atoi(v[1]);uint64_t base=strtoull(v[2],0,16);uint32_t alvo=strtoul(v[3],0,16);char s[300];uint32_t ult=0,uval=0;int vezes=0;
 for(;;){sleep(2);sprintf(s,"/proc/%d/task",pid);DIR*d=opendir(s);if(!d)return 0;struct dirent*e;
 while((e=readdir(d))){int id=atoi(e->d_name);if(!id)continue;char nome[64]="";sprintf(s,"/proc/%d/task/%d/comm",pid,id);FILE*f=fopen(s,"r");if(f){fgets(nome,64,f);fclose(f);}if(!strstr(nome,"UnityG"))continue;
  if(ptrace(PTRACE_SEIZE,id,0,0))continue;ptrace(PTRACE_INTERRUPT,id,0,0);int w;waitpid(id,&w,__WALL);struct user_regs_struct r;ptrace(PTRACE_GETREGS,id,0,&r);uint32_t ach=0,val=0;
  uint64_t cand[2100];int n=0;cand[n++]=r.r15;cand[n++]=r.rbx;cand[n++]=r.rbp;cand[n++]=r.r12;cand[n++]=r.r13;cand[n++]=r.r14;for(int i=0;i<2048;i++){uint64_t x;if(!le(r.rsp+i*8,&x,8))break;cand[n++]=x;}
  for(int i=0;i<n&&!ach;i++){uint32_t g[16];if(cand[i]<0x10000||(cand[i]&15)||!le(cand[i],g,64)||(g[14]&~1u)!=(alvo&~1u))continue;uint32_t q[2],at;if(le(base+g[0],q,8)&&q[0]>0x10000&&le(base+q[0],&at,4)&&at!=q[1]){ach=q[0];val=q[1];}}
  if(ach&&ach==ult&&val==uval&&++vezes>=2){struct iovec l={&val,4},rr={(void*)(base+ach),4};process_vm_writev(pid,&l,1,&rr,1,0);printf("destravou %x = %u\n",ach,val);fflush(stdout);vezes=0;}
  if(ach!=ult||val!=uval)vezes=0;ult=ach;uval=val;
  ptrace(PTRACE_DETACH,id,0,0);}closedir(d);}
}
