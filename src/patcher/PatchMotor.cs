// Ajustes nos modulos gerenciados da Unity 2018.2.19f1 (pasta Managed do player PSP2), so para o build de Vita.
// 1. UnityEventBase guarda o nome completo do tipo em cada evento (~260 B por evento, ~9 MB no menu) e nunca le: so o editor usa.
// 2. TextGenerator reserva os vertices de cada Text na criacao, mesmo inativo (~9 MB no menu): passa a crescer quando o texto e desenhado.
using System; using System.IO; using System.Linq; using Mono.Cecil; using Mono.Cecil.Cil;
static class PatchMotor {
    static void Main(string[] a) {
        Func<string, AssemblyDefinition> abrir = f => { var r = new DefaultAssemblyResolver(); r.AddSearchDirectory(a[0]); return AssemblyDefinition.ReadAssembly(new MemoryStream(File.ReadAllBytes(a[0] + "/" + f)), new ReaderParameters { AssemblyResolver = r }); };
        var c = abrir("UnityEngine.CoreModule.dll"); int n = 0;
        foreach (var m in c.MainModule.GetType("UnityEngine.Events.UnityEventBase").Methods.Where(m => m.HasBody)) {
            var I = m.Body.Instructions;
            for (int i = 0; i < I.Count; i++) if (I[i].OpCode == OpCodes.Stfld && ((FieldReference)I[i].Operand).Name == "m_TypeName") {
                if (!((MethodReference)I[i - 1].Operand).Name.EndsWith("get_AssemblyQualifiedName") || I[i - 4].OpCode != OpCodes.Ldarg_0) throw new Exception(m.FullName);
                for (int k = i - 4; k <= i; k++) { I[k].OpCode = OpCodes.Nop; I[k].Operand = null; } n++;
            }
        }
        if (n != 2) throw new Exception("UnityEventBase: " + n); c.Write(a[0] + "/UnityEngine.CoreModule.dll");
        var t = abrir("UnityEngine.TextRenderingModule.dll"); int v = 0;
        var ct = t.MainModule.GetType("UnityEngine.TextGenerator").Methods.Single(m => m.IsConstructor && m.Parameters.Count == 1); var il = ct.Body.GetILProcessor();
        foreach (var i in ct.Body.Instructions.Where(i => i.OpCode == OpCodes.Newobj).ToList()) { il.InsertBefore(i, il.Create(OpCodes.Pop)); il.InsertBefore(i, il.Create(OpCodes.Ldc_I4_0)); v++; }
        if (v != 3) throw new Exception("TextGenerator: " + v);
        // 2b. Cada Text guardava uma copia C# dos vertices (76 B cada) so para nao pedir de novo a engine: agora ha uma lista de trabalho comum a todos, usada na hora.
        { var tg = t.MainModule.GetType("UnityEngine.TextGenerator"); var fv = tg.Fields.Single(f => f.Name == "m_Verts"); var fs = new FieldDefinition("s_FantasianVerts", FieldAttributes.Static | FieldAttributes.Private, fv.FieldType); tg.Fields.Add(fs);
          var ci = ct.Body.Instructions; MethodReference nl = null; for (int i = 1; i < ci.Count; i++) if (ci[i].OpCode == OpCodes.Stfld && ((FieldReference)ci[i].Operand).Name == "m_Verts") nl = (MethodReference)ci[i - 1].Operand;
          var gv = tg.Methods.Single(m => m.Name == "get_verts"); var gm = tg.Methods.Single(m => m.Name == "GetVertices"); gv.Body = new MethodBody(gv); var g2 = gv.Body.GetILProcessor(); var pula = Instruction.Create(OpCodes.Ldarg_0);
          g2.Emit(OpCodes.Ldsfld, fs); g2.Emit(OpCodes.Brtrue, pula); g2.Emit(OpCodes.Ldc_I4, 1024); g2.Emit(OpCodes.Newobj, nl); g2.Emit(OpCodes.Stsfld, fs); g2.Append(pula); g2.Emit(OpCodes.Ldsfld, fs); g2.Emit(OpCodes.Call, gm); g2.Emit(OpCodes.Ldsfld, fs); g2.Emit(OpCodes.Ret); }
        // 2c. Interface: a malha de cada elemento ia com normal, tangente e mais 3 UVs (76 B por vertice). Os Canvas do jogo tem additionalShaderChannels = None, ou seja,
        //     nada disso chega a tela: ficam posicao, cor e UV (24 B). Eram ~200 mil vertices guardados.
        { var u = abrir("UnityEngine.UI.dll"); var fm = u.MainModule.GetType("UnityEngine.UI.VertexHelper").Methods.Single(m => m.Name == "FillMesh"); var I = fm.Body.Instructions; int q = 0;
          for (int i = 0; i < I.Count; i++) if (I[i].OpCode == OpCodes.Callvirt && I[i - 1].OpCode == OpCodes.Ldfld && new[] { "m_Uv1S", "m_Uv2S", "m_Uv3S", "m_Normals", "m_Tangents" }.Contains(((FieldReference)I[i - 1].Operand).Name)) {
              int k = i; while (I[k].OpCode != OpCodes.Ldarg_1) k--; for (; k <= i; k++) { I[k].OpCode = OpCodes.Nop; I[k].Operand = null; } q++; }
          if (q != 5) throw new Exception("FillMesh: " + q);
          var mg = u.MainModule.Import(abrir("Fantasian.UnityCompat.dll").MainModule.GetType("Fantasian.Compat.Imagem").Methods.Single(m => m.Name == "Margem")); int np = 0;
          foreach (var tt in u.MainModule.GetTypes()) foreach (var m in tt.Methods.Where(m => m.HasBody)) foreach (var i in m.Body.Instructions) if (i.OpCode == OpCodes.Call && ((MethodReference)i.Operand).Name == "GetPadding") { i.Operand = mg; np++; }
          if (np < 2) throw new Exception("GetPadding: " + np);
          // 2d. Interface escondida fica na espera em vez de gerar malha: Fantasian.Compat.Oculta (INSTRUI=1 mede cada elemento, so para diagnostico).
          { bool mede = Environment.GetEnvironmentVariable("INSTRUI") == "1"; var uc = abrir("Fantasian.UnityCompat.dll").MainModule; var mr = u.MainModule.Import(uc.GetType(mede ? "Fantasian.Compat.MedeUI" : "Fantasian.Compat.Oculta").Methods.Single(m => m.Name == "Rebuild")); int nr = 0;
            var pu = u.MainModule.GetType("UnityEngine.UI.CanvasUpdateRegistry").Methods.Single(m => m.Name == "PerformUpdate");
            foreach (var i in pu.Body.Instructions) if (i.OpCode == OpCodes.Callvirt && ((MethodReference)i.Operand).Name == "Rebuild") { i.OpCode = OpCodes.Call; i.Operand = mr; nr++; }
            var qu = u.MainModule.Import(uc.GetType("Fantasian.Compat.Oculta").Methods.Single(m => m.Name == "Quieta"));
            foreach (var par in new[] { "UnityEngine.UI.ScrollRect/LateUpdate", "UnityEngine.UI.RectMask2D/PerformClipping" }) { var q = par.Split('/'); var mq = u.MainModule.GetType(q[0]).Methods.Single(m => m.Name == q[1]); var i0 = mq.Body.Instructions[0]; var pq = mq.Body.GetILProcessor();
                pq.InsertBefore(i0, Instruction.Create(OpCodes.Ldarg_0)); pq.InsertBefore(i0, Instruction.Create(OpCodes.Call, qu)); pq.InsertBefore(i0, Instruction.Create(OpCodes.Brfalse, i0)); pq.InsertBefore(i0, Instruction.Create(OpCodes.Ret)); }
            if (nr != 2) throw new Exception("PerformUpdate: " + nr); pu.Body.GetILProcessor().InsertBefore(pu.Body.Instructions[0], Instruction.Create(OpCodes.Call, u.MainModule.Import(uc.GetType("Fantasian.Compat.Oculta").Methods.Single(m => m.Name == "Antes")))); Console.WriteLine("interface: " + (mede ? "medindo" : "normal")); }
          u.Write(a[0] + "/UnityEngine.UI.novo"); }
        t.Write(a[0] + "/UnityEngine.TextRenderingModule.dll");
        // 3. XNode varria todos os tipos de todos os assemblies (cria os metadados de execucao de cada um, varios MB): a lista de nos ja sai pronta daqui.
        var j = abrir("Fantasian.Game.dll"); var fp = abrir("Fantasian.Firstpass.dll"); var mf = fp.MainModule; var nos = new System.Collections.Generic.List<string>();
        foreach (var x in new[] { j, fp }) foreach (var q in x.MainModule.GetTypes().Where(q => !q.IsAbstract)) for (var b = q.BaseType; b != null; b = b.Resolve().BaseType) if (b.FullName == "XNode.Node") { nos.Add(q.FullName + ", " + x.Name.Name); break; }
        if (nos.Count < 12) throw new Exception("XNode: " + nos.Count);
        var bc = mf.GetType("XNode.NodeDataCache").Methods.Single(m => m.Name == "BuildCache"); var bi = bc.Body.Instructions.ToList(); var gp = bc.Body.GetILProcessor();
        var novo = (MethodReference)bi.First(i => i.OpCode == OpCodes.Newobj && ((MethodReference)i.Operand).DeclaringType.Name == "PortDataCache").Operand; var campo = (FieldReference)bi.First(i => i.OpCode == OpCodes.Stsfld).Operand;
        var cp = (MethodReference)bi.First(i => i.OpCode == OpCodes.Call && ((MethodReference)i.Operand).Name == "CachePorts").Operand; var tr = cp.Parameters[0].ParameterType;
        var gt = new MethodReference("GetType", tr, tr); gt.Parameters.Add(new ParameterDefinition(mf.TypeSystem.String));
        bc.Body = new MethodBody(bc); gp = bc.Body.GetILProcessor(); gp.Emit(OpCodes.Newobj, novo); gp.Emit(OpCodes.Stsfld, campo);
        foreach (var s in nos) { gp.Emit(OpCodes.Ldstr, s); gp.Emit(OpCodes.Call, gt); gp.Emit(OpCodes.Call, cp); }
        gp.Emit(OpCodes.Ret);
        // 3b. Cada no, ao acordar, remontava o nome completo do tipo de cada porta por reflexao, que ja vem gravado no asset: so monta se faltar.
        { var sv = mf.GetType("XNode.NodePort").Methods.Single(m => m.Name == "set_ValueType"); var I = sv.Body.Instructions; var q = sv.Body.GetILProcessor(); var st = I.Single(i => i.OpCode == OpCodes.Stfld && ((FieldReference)i.Operand).Name == "_typeQualifiedName"); var ini = st.Previous.Previous.Previous;
          if (ini.OpCode != OpCodes.Ldarg_0) throw new Exception("set_ValueType"); var br = I.Single(i => i.OpCode == OpCodes.Brfalse_S || i.OpCode == OpCodes.Brfalse); br.OpCode = OpCodes.Brfalse;
          q.InsertBefore(ini, q.Create(OpCodes.Ldarg_0)); q.InsertBefore(ini, q.Create(OpCodes.Ldfld, (FieldReference)st.Operand)); q.InsertBefore(ini, q.Create(OpCodes.Brtrue, I.Last())); }
        // 4. mscorlib: IsReferenceOrContainsReferences<T> (chamada em todo Pop/Clear de lista e pilha, inclusive a cada quadro pela interface) decidia por reflexao; no
        //    CLR e uma constante do JIT: agora fica guardada por tipo num campo estatico generico. E StartsWith/EndsWith/IndexOf(string) usavam as tabelas de cultura: ordinal.
        { var ms = abrir("mscorlib.dll"); var rh = ms.MainModule.GetType("System.Runtime.CompilerServices.RuntimeHelpers").Methods.Single(m => m.Name == "IsReferenceOrContainsReferences"); ILProcessor g;
          { var mm = ms.MainModule; var len = new MethodDefinition("FantasianReferencias", rh.Attributes, mm.TypeSystem.Boolean); var gl = new GenericParameter("T", len); len.GenericParameters.Add(gl);      // o corpo original, agora so executado uma vez por tipo
            g = len.Body.GetILProcessor(); var volta = Instruction.Create(OpCodes.Ldc_I4_1); foreach (var i in rh.Body.Instructions) { var n2 = i.OpCode == OpCodes.Ldtoken ? Instruction.Create(OpCodes.Ldtoken, (TypeReference)gl) : i.OpCode.FlowControl == FlowControl.Cond_Branch ? Instruction.Create(OpCodes.Brfalse, volta) : i.OpCode == OpCodes.Ldc_I4_1 ? volta : i.Operand == null ? Instruction.Create(i.OpCode) : i.Operand is MethodReference ? Instruction.Create(i.OpCode, (MethodReference)i.Operand) : Instruction.Create(i.OpCode, (TypeReference)i.Operand); g.Append(n2); }
            rh.DeclaringType.Methods.Add(len);
            var tc = new TypeDefinition("System.Runtime.CompilerServices", "FantasianReferencias`1", TypeAttributes.Class | TypeAttributes.Abstract | TypeAttributes.Sealed | TypeAttributes.BeforeFieldInit | TypeAttributes.NotPublic, mm.TypeSystem.Object); var gt2 = new GenericParameter("T", tc); tc.GenericParameters.Add(gt2); mm.Types.Add(tc);
            var fc = new FieldDefinition("tem", FieldAttributes.Static | FieldAttributes.Assembly | FieldAttributes.InitOnly, mm.TypeSystem.Boolean); tc.Fields.Add(fc);
            Func<TypeReference, FieldReference> campoDe = q => { var gi = new GenericInstanceType(tc); gi.GenericArguments.Add(q); return new FieldReference("tem", mm.TypeSystem.Boolean, gi); };
            var cc = new MethodDefinition(".cctor", MethodAttributes.Static | MethodAttributes.Private | MethodAttributes.HideBySig | MethodAttributes.SpecialName | MethodAttributes.RTSpecialName, mm.TypeSystem.Void); tc.Methods.Add(cc); g = cc.Body.GetILProcessor(); var gm2 = new GenericInstanceMethod(len); gm2.GenericArguments.Add(gt2); g.Emit(OpCodes.Call, gm2); g.Emit(OpCodes.Stsfld, campoDe(gt2)); g.Emit(OpCodes.Ret);
            rh.Body = new MethodBody(rh); g = rh.Body.GetILProcessor(); g.Emit(OpCodes.Ldsfld, campoDe(rh.GenericParameters[0])); g.Emit(OpCodes.Ret); }
          var ts = ms.MainModule.GetType("System.String"); int z = 0;
          foreach (var nm in new[] { "StartsWith", "EndsWith", "IndexOf", "LastIndexOf" }) { var de = ts.Methods.Single(m => m.Name == nm && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.FullName == "System.String");
              var pa = ts.Methods.Single(m => m.Name == nm && m.Parameters.Count == 2 && m.Parameters[0].ParameterType.FullName == "System.String" && m.Parameters[1].ParameterType.Name == "StringComparison");
              de.Body = new MethodBody(de); g = de.Body.GetILProcessor(); g.Emit(OpCodes.Ldarg_0); g.Emit(OpCodes.Ldarg_1); g.Emit(OpCodes.Ldc_I4_4); g.Emit(OpCodes.Call, pa); g.Emit(OpCodes.Ret); z++; }
          if (z != 4) throw new Exception("String"); ms.Write(a[0] + "/mscorlib.novo"); }
        fp.Write(a[0] + "/Fantasian.Firstpass.novo");
        Console.WriteLine("motor: " + nos.Count + " nos do XNode; " + n + " gravacoes de nome e " + v + " reservas removidas");
    }
}
