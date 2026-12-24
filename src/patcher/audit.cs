using System;using System.Linq;using System.IO;using System.Collections.Generic;using Mono.Cecil;using Mono.Cecil.Cil;
// Resolve TODA referencia de tipo/membro/assinatura do assembly contra os diretorios dados.
class A{static void Main(string[] a){var r=new DefaultAssemblyResolver();foreach(var d in r.GetSearchDirectories())r.RemoveSearchDirectory(d);foreach(var d in a.Skip(1))r.AddSearchDirectory(d);
var asm=AssemblyDefinition.ReadAssembly(a[0],new ReaderParameters{AssemblyResolver=r});var m=asm.MainModule;var bad=new SortedDictionary<string,HashSet<string>>();int n=0;
Action<string,string> B=(k,w)=>{HashSet<string> s;if(!bad.TryGetValue(k,out s))bad[k]=s=new HashSet<string>();s.Add(w);};
foreach(var x in m.AssemblyReferences){try{if(r.Resolve(x)==null)B("ASM "+x.Name,"");}catch{B("ASM "+x.Name,"");}}
foreach(var t in m.GetTypeReferences()){n++;try{if(t.Resolve()==null)B("TYPE ["+t.Scope.Name+"] "+t.FullName,"");}catch(AssemblyResolutionException){B("TYPE ["+t.Scope.Name+"] "+t.FullName,"");}}
foreach(var t in m.GetTypes())foreach(var q in t.Methods)if(q.HasBody)foreach(var i in q.Body.Instructions){var o=i.Operand as MemberReference;if(o==null||o is TypeReference)continue;if(o is MethodDefinition||o is FieldDefinition)continue;n++;bool ok=false;try{var mr=o as MethodReference;if(mr!=null){if(mr.DeclaringType.IsArray)ok=true;else ok=mr.Resolve()!=null;}else{var f=o as FieldReference;ok=f==null||f.Resolve()!=null;}}catch(AssemblyResolutionException){}if(!ok)B("MEMBER "+o.FullName,t.FullName+"::"+q.Name);}
foreach(var t in m.GetTypes())foreach(var q in t.Methods)foreach(var ov in q.Overrides){n++;MethodDefinition d=null;try{d=ov.Resolve();}catch{}if(d==null)B("OVERRIDE "+ov.FullName,t.FullName);}
Console.WriteLine("refs "+n+" nao resolvidas "+bad.Count);foreach(var k in bad)Console.WriteLine(k.Key+"  <"+k.Value.Count+"> "+string.Join(", ",k.Value.Take(2)));}}
