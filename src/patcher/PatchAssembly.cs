// Adapta assemblies do FANTASIAN (Unity 2022.3) para os modulos da Unity 2018.2.19f1.
// Uso: PatchAssembly <entrada.dll> <saida.dll> <novoNome> <relatorio.txt> <dirs de resolucao...>
//   o ultimo diretorio e o dos modulos da 2018; Fantasian.UnityCompat.dll precisa estar em um deles.
using System; using System.Collections.Generic; using System.IO; using System.Linq;
using Mono.Cecil; using Mono.Cecil.Cil;

static class PatchAssembly {
    static readonly Dictionary<string, string> renomear = new Dictionary<string, string> {
        { "Assembly-CSharp", "Fantasian.Game" }, { "Assembly-CSharp-firstpass", "Fantasian.Firstpass" } };

    static TypeReference Raiz(TypeReference t) { while (t.DeclaringType != null) t = t.DeclaringType; return t; }

    static int Main(string[] a) {
        string entrada = a[0], saida = a[1], nome = a[2];
        var res = new DefaultAssemblyResolver();
        foreach (var d in res.GetSearchDirectories()) res.RemoveSearchDirectory(d);
        foreach (var d in a.Skip(4)) res.AddSearchDirectory(d);
        var asm = AssemblyDefinition.ReadAssembly(entrada, new ReaderParameters { AssemblyResolver = res });
        var mod = asm.MainModule;
        var log = new SortedDictionary<string, int>();
        Action<string> anotar = k => { int n; log.TryGetValue(k, out n); log[k] = n + 1; };

        // Indice de todos os tipos publicos disponiveis na 2018 + compat.
        string dirUnity = a.Last();
        var compat = res.Resolve(new AssemblyNameReference("Fantasian.UnityCompat", new Version(0, 0, 0, 0)));
        var api = compat.MainModule.GetType("Fantasian.Compat.Api");
        var onde = new Dictionary<string, AssemblyDefinition>();
        foreach (var f in Directory.GetFiles(dirUnity, "UnityEngine*.dll").Concat(new[] { Path.Combine(dirUnity, "System.dll") })) {
            var d = AssemblyDefinition.ReadAssembly(f, new ReaderParameters { AssemblyResolver = res });
            foreach (var t in d.MainModule.Types) if (t.IsPublic && !onde.ContainsKey(t.FullName)) onde[t.FullName] = d;
        }
        foreach (var t in compat.MainModule.Types) if (t.IsPublic) onde[t.FullName] = compat;

        Func<AssemblyDefinition, AssemblyNameReference> refDe = d => {
            var r = mod.AssemblyReferences.FirstOrDefault(x => x.Name == d.Name.Name);
            if (r == null) { r = new AssemblyNameReference(d.Name.Name, d.Name.Version) { PublicKeyToken = d.Name.PublicKeyToken }; mod.AssemblyReferences.Add(r); }
            return r;
        };

        // 1. Tipos que mudaram de namespace, nome ou modulo.
        foreach (var t in mod.GetTypeReferences().ToList()) {
            if (t.FullName == "UnityEngine.Rendering.RenderPipelineAsset" || t.FullName == "UnityEngine.Rendering.ScriptableRenderContext") {
                t.Namespace = "UnityEngine.Experimental.Rendering"; anotar("namespace " + t.FullName);
            }
            if (t.FullName == "UnityEngine.UI.InputField/EndEditEvent") { t.Name = "SubmitEvent"; anotar("tipo " + t.FullName); }
        }
        foreach (var t in mod.GetTypeReferences().ToList()) {
            if (t.DeclaringType != null) continue;
            TypeDefinition def = null;
            try { def = t.Resolve(); } catch (AssemblyResolutionException) { }
            if (def != null) continue;
            AssemblyDefinition d;
            if (!onde.TryGetValue(t.FullName, out d)) continue;
            anotar("modulo " + t.FullName + ": " + t.Scope.Name + " -> " + d.Name.Name);
            t.Scope = refDe(d);
        }

        // 2. Chamadas a metodos que nao existem na 2018 -> Fantasian.Compat.Api.
        var tipos = mod.GetTypes().ToList();
        foreach (var t in tipos) foreach (var m in t.Methods) {
            foreach (var at in m.CustomAttributes.Where(x => x.AttributeType.FullName == "UnityEngine.RuntimeInitializeOnLoadMethodAttribute").ToList())
                if (at.ConstructorArguments.Count == 1 && Convert.ToInt32(at.ConstructorArguments[0].Value) > 1) {
                    at.ConstructorArguments[0] = new CustomAttributeArgument(at.ConstructorArguments[0].Type, 1);
                    anotar("RuntimeInitializeOnLoad -> BeforeSceneLoad em " + m.FullName);
                }
            if (!m.HasBody) continue;
            foreach (var i in m.Body.Instructions) {
                var r = i.Operand as MethodReference;
                if (r == null || r is MethodDefinition || r.DeclaringType.IsArray) continue;
                // O tipo de retorno/parametro trocado de nome muda a assinatura, entao resolver sempre de novo.
                MethodDefinition def = null;
                try { def = r.Resolve(); } catch (AssemblyResolutionException) { }
                if (def != null) continue;
                string alvo = Raiz(r.DeclaringType).Name + "_" + r.Name;
                int n = r.Parameters.Count + (r.HasThis ? 1 : 0);
                var cand = api.Methods.Where(x => x.Name == alvo && x.Parameters.Count == n
                    && x.GenericParameters.Count == (r is GenericInstanceMethod ? ((GenericInstanceMethod)r).GenericArguments.Count : 0)
                    && Enumerable.Range(0, r.Parameters.Count).All(k => x.Parameters[k + n - r.Parameters.Count].ParameterType.FullName == r.Parameters[k].ParameterType.FullName
                        || r.Parameters[k].ParameterType.ContainsGenericParameter)).ToList();
                if (cand.Count != 1) { anotar("SEM SHIM (" + cand.Count + ") " + r.FullName); continue; }
                if (i.OpCode.Code == Code.Ldftn || i.OpCode.Code == Code.Ldvirtftn || i.OpCode.Code == Code.Newobj) { anotar("SEM SHIM (" + i.OpCode + ") " + r.FullName); continue; }
                if (i.Previous != null && i.Previous.OpCode.Code == Code.Constrained) { anotar("SEM SHIM (constrained) " + r.FullName); continue; }
                MethodReference novo = mod.ImportReference(cand[0]);
                if (r is GenericInstanceMethod) { var g = new GenericInstanceMethod(novo); foreach (var x in ((GenericInstanceMethod)r).GenericArguments) g.GenericArguments.Add(x); novo = g; }
                i.OpCode = OpCodes.Call; i.Operand = novo;
                anotar("shim " + r.DeclaringType.Name + "::" + r.Name);
            }
        }

        // Modulos que nao existem na 2018 (InputLegacyModule): sem uso depois do passo 1, a referencia sai.
        foreach (var x in mod.AssemblyReferences.ToList()) {
            bool existe = true;
            try { res.Resolve(x); } catch (AssemblyResolutionException) { existe = false; }
            if (existe) continue;
            if (mod.GetTypeReferences().Any(t => t.Scope == x)) { anotar("SEM SHIM (modulo em uso) " + x.Name); continue; }
            mod.AssemblyReferences.Remove(x); anotar("modulo removido " + x.Name);
        }

        // O jogo referencia a classe de bibliotecas AOT (token 7cec85d7bea7798e), que so existe no player IL2CPP.
        // No Editor e no PC valem as do Mono; o il2cpp resolve pelo nome.
        foreach (var x in mod.AssemblyReferences.Where(x => x.Name.StartsWith("System") && BitConverter.ToString(x.PublicKeyToken) == "7C-EC-85-D7-BE-A7-79-8E")) {
            x.PublicKeyToken = new byte[] { 0xb7, 0x7a, 0x5c, 0x56, 0x19, 0x34, 0xe0, 0x89 }; anotar("token do Mono em " + x.Name);
        }

        // 3. Nome do assembly: a Unity reserva Assembly-CSharp para os scripts do projeto.
        asm.Name.Name = nome; mod.Name = nome + ".dll";
        foreach (var x in mod.AssemblyReferences) if (renomear.ContainsKey(x.Name)) { anotar("referencia " + x.Name + " -> " + renomear[x.Name]); x.Name = renomear[x.Name]; }
        asm.Write(saida);
        File.WriteAllLines(a[3], log.Select(k => k.Value.ToString().PadLeft(6) + "  " + k.Key));
        int sem = log.Keys.Count(k => k.StartsWith("SEM SHIM"));
        Console.WriteLine(nome + ": " + log.Values.Sum() + " alteracoes, " + sem + " sem shim");
        return sem == 0 ? 0 : 2;
    }
}
