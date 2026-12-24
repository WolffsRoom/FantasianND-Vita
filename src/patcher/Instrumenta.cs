// So para medir no Vita3K: cronometra todo Update/LateUpdate/FixedUpdate/OnPreRender... de MonoBehaviour do jogo (Perfil.Fim).
using System;using System.Linq;using Mono.Cecil;using Mono.Cecil.Cil;
class P{ static void Main(string[] a){
 var res=new DefaultAssemblyResolver();foreach(var d in a[2].Split(':'))res.AddSearchDirectory(d);var m=ModuleDefinition.ReadModule(a[0],new ReaderParameters{AssemblyResolver=res});
 var uc=ModuleDefinition.ReadModule(a[3],new ReaderParameters{AssemblyResolver=res});var pf=uc.GetType("Fantasian.Port.Perfil");var ag=m.Import(pf.Methods.First(x=>x.Name=="Agora"));var fi=m.Import(pf.Methods.First(x=>x.Name=="Fim"));int n=0;
 var nomes=new[]{"Update","LateUpdate","FixedUpdate","OnPreRender","OnPostRender","OnPreCull","OnRenderImage","OnWillRenderObject","ManagedUpdate","UpdateProcess","MoveNext"};
 foreach(var t in m.GetTypes())foreach(var x in t.Methods)if(x.HasBody&&nomes.Contains(x.Name)&&(x.Name!="MoveNext"||t.Name.Contains("d__"))){
  var b=x.Body;foreach(var i in b.Instructions){var q=i.OpCode.Name;if(i.OpCode.OperandType==OperandType.ShortInlineBrTarget){var lon=typeof(OpCodes).GetFields().Select(g=>(OpCode)g.GetValue(null)).First(o=>o.Name==q.Substring(0,q.Length-2));i.OpCode=lon;}}var v=new VariableDefinition(m.TypeSystem.UInt32);b.Variables.Add(v);b.InitLocals=true;var il=b.GetILProcessor();var f=b.Instructions[0];il.InsertBefore(f,il.Create(OpCodes.Call,ag));il.InsertBefore(f,il.Create(OpCodes.Stloc,v));
  foreach(var r in b.Instructions.Where(i=>i.OpCode==OpCodes.Ret).ToList()){ r.OpCode=OpCodes.Ldstr;r.Operand=t.FullName+"."+x.Name; var i2=il.Create(OpCodes.Ldloc,v);il.InsertAfter(r,i2);var i3=il.Create(OpCodes.Call,fi);il.InsertAfter(i2,i3);il.InsertAfter(i3,il.Create(OpCodes.Ret));}
  n++;}
 m.Write(a[1]);Console.WriteLine("instrumentados "+n);}}
