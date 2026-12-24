// Segunda passada sobre Fantasian.Game.dll: tira Steam, Apple Arcade e a interface do Rewired e prepara o SLua.
// Uso: PatchPlataforma <entrada> <saida> <pc|psp2> <relatorio.txt> <dirs de resolucao...>
using System; using System.Collections.Generic; using System.IO; using System.Linq;
using Mono.Cecil; using Mono.Cecil.Cil;

static class PatchPlataforma {
    static ModuleDefinition mod; static readonly List<string> log = new List<string>();
    static TypeDefinition Tipo(string n) { var t = mod.GetTypes().FirstOrDefault(x => x.FullName == n); if (t == null) throw new Exception("tipo nao encontrado: " + n); return t; }
    static MethodDefinition Metodo(TypeDefinition t, string n) { return t.Methods.Single(m => m.Name == n); }
    static void Corpo(MethodDefinition m, Action<ILProcessor> f) { m.Body = new MethodBody(m); f(m.Body.GetILProcessor()); log.Add("corpo trocado: " + m.FullName); }
    static void Padrao(MethodDefinition m) {
        Corpo(m, il => {
            foreach (var p in m.Parameters.Where(p => p.IsOut)) {
                il.Emit(OpCodes.Ldarg, p); il.Emit(OpCodes.Initobj, ((ByReferenceType)p.ParameterType).ElementType);
            }
            if (m.ReturnType.MetadataType != MetadataType.Void) {
                m.Body.InitLocals = true; var v = new VariableDefinition(m.ReturnType); m.Body.Variables.Add(v); il.Emit(OpCodes.Ldloc, v);
            }
            il.Emit(OpCodes.Ret);
        });
    }

    // 6q. Idiomas das traducoes de fas (Fantasian.Idiomas.cs): catalogo proprio, janela "MultiLanguage" do titulo e nomes nativos.
    static void Idiomas(DefaultAssemblyResolver res, Func<string, string, MethodReference> compat) {
            Func<string, MethodReference> idi = n => compat("Fantasian.Compat.Idiomas", n);
            Func<MethodDefinition, string, Instruction> acha = (m, n) => m.Body.Instructions.Single(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == n);
            var mcs = Tipo("MessageCatalogSelector"); var mc = Tipo("MessageCatalog"); var ent = mc.NestedTypes.Single(t => t.Name == "Entry"); var dic = mc.NestedTypes.Single(t => t.Name == "MessageDictionary");
            Corpo(Metodo(mcs, "GetMessageCatalogPath"), il => { il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, idi("Catalogo")); il.Emit(OpCodes.Ret); });
            var carga = Metodo(mcs, "Load"); var lres = acha(carga, "LoadResources"); var unl = acha(carga, "UnloadResource");
            // DatabaseManager.LoadResources<ScriptableObject qualquer>: CreateInstance<MessageCatalog> sai do metodo generico da engine.
            var criaG = mod.ImportReference(res.Resolve(new AssemblyNameReference("UnityEngine.CoreModule", new Version(0, 0, 0, 0))).MainModule.GetType("UnityEngine.ScriptableObject").Methods.Single(m => m.Name == "CreateInstance" && m.HasGenericParameters));
            var cria = new GenericInstanceMethod(criaG); cria.GenericArguments.Add(mc);
            var dref = (MethodReference)Metodo(mc, "CheckMessageId").Body.Instructions.Single(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "ContainsKey").Operand;     // Dictionary<string, Entry>
            var poe = new MethodReference("set_Item", mod.TypeSystem.Void, dref.DeclaringType) { HasThis = true }; var gd = ((GenericInstanceType)dref.DeclaringType).ElementType;
            poe.Parameters.Add(new ParameterDefinition(gd.GenericParameters[0])); poe.Parameters.Add(new ParameterDefinition(gd.GenericParameters[1]));
            Func<string, FieldDefinition> ce = n => ent.Fields.Single(f => f.Name == n);
            var novoC = new MethodDefinition("FantasianCarregar", Mono.Cecil.MethodAttributes.Private | Mono.Cecil.MethodAttributes.Static | Mono.Cecil.MethodAttributes.HideBySig, mc); novoC.Parameters.Add(new ParameterDefinition("caminho", ParameterAttributes.None, mod.TypeSystem.String)); mcs.Methods.Add(novoC);
            Corpo(novoC, il => {
                var str1 = new ArrayType(mod.TypeSystem.String); var t = new VariableDefinition(new ArrayType(str1)); var c = new VariableDefinition(mc); var d = new VariableDefinition(dic); var i0 = new VariableDefinition(mod.TypeSystem.Int32); var e = new VariableDefinition(ent);
                foreach (var v in new[] { t, c, d, i0, e }) il.Body.Variables.Add(v); il.Body.InitLocals = true;
                var extra = Instruction.Create(OpCodes.Ldarg_0); var teste = Instruction.Create(OpCodes.Ldloc, i0); var laco = Instruction.Create(OpCodes.Newobj, ent.Methods.Single(m => m.IsConstructor && !m.IsStatic));
                Action<int> peca = k => { il.Emit(OpCodes.Ldloc, t); il.Emit(OpCodes.Ldc_I4, k); il.Emit(OpCodes.Ldelem_Ref); il.Emit(OpCodes.Ldloc, i0); il.Emit(OpCodes.Ldelem_Ref); };
                il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, idi("Extra")); il.Emit(OpCodes.Brtrue, extra); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, (MethodReference)lres.Operand); il.Emit(OpCodes.Ret);
                il.Append(extra); il.Emit(OpCodes.Call, idi("Ler")); il.Emit(OpCodes.Stloc, t); il.Emit(OpCodes.Call, cria); il.Emit(OpCodes.Stloc, c);
                il.Emit(OpCodes.Newobj, dic.Methods.Single(m => m.IsConstructor && !m.IsStatic && !m.HasParameters)); il.Emit(OpCodes.Stloc, d); il.Emit(OpCodes.Ldloc, c); il.Emit(OpCodes.Ldloc, d); il.Emit(OpCodes.Stfld, mc.Fields.Single(f => f.Name == "messageDictionary"));
                il.Emit(OpCodes.Br, teste); il.Append(laco); il.Emit(OpCodes.Stloc, e);
                il.Emit(OpCodes.Ldloc, e); peca(1); il.Emit(OpCodes.Stfld, ce("Message")); il.Emit(OpCodes.Ldloc, e); peca(2); il.Emit(OpCodes.Stfld, ce("VoiceId"));
                il.Emit(OpCodes.Ldloc, d); peca(0); il.Emit(OpCodes.Ldloc, e); il.Emit(OpCodes.Callvirt, poe);
                il.Emit(OpCodes.Ldloc, i0); il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Add); il.Emit(OpCodes.Stloc, i0);
                il.Append(teste); il.Emit(OpCodes.Ldloc, t); il.Emit(OpCodes.Ldc_I4_0); il.Emit(OpCodes.Ldelem_Ref); il.Emit(OpCodes.Ldlen); il.Emit(OpCodes.Conv_I4); il.Emit(OpCodes.Blt, laco); il.Emit(OpCodes.Ldloc, c); il.Emit(OpCodes.Ret);
            });
            var solta = new MethodDefinition("FantasianSoltar", Mono.Cecil.MethodAttributes.Private | Mono.Cecil.MethodAttributes.Static | Mono.Cecil.MethodAttributes.HideBySig, mod.TypeSystem.Void); solta.Parameters.Add(new ParameterDefinition("caminho", ParameterAttributes.None, mod.TypeSystem.String)); mcs.Methods.Add(solta);
            var velhoU = (MethodReference)unl.Operand;
            Corpo(solta, il => { var fim = Instruction.Create(OpCodes.Ret); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, idi("Extra")); il.Emit(OpCodes.Brtrue, fim); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, velhoU); il.Append(fim); });
            lres.Operand = novoC; unl.Operand = solta;

            Action<MethodDefinition, string, string> depois = (m, chamada, nossa) => { var i = acha(m, chamada); m.Body.Instructions.Insert(m.Body.Instructions.IndexOf(i) + 1, Instruction.Create(OpCodes.Call, idi(nossa))); };
            depois(Metodo(Tipo("GameOption"), "GetMessageWindowSettings"), "GetLanguageType", "Base");      // texto com letras latinas/cirilicas: mesma velocidade do ingles
            { var rf = Metodo(Tipo("DatabaseManager"), "ReloadFontPack").Body.Instructions; rf.Insert(rf.IndexOf(rf.First(i => i.OpCode == OpCodes.Box)), Instruction.Create(OpCodes.Call, idi("Base"))); }
            Corpo(Metodo(Tipo("SystemDataContainer"), "GetLanguageType"), il => {
                il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldstr, "LanguageType"); il.Emit(OpCodes.Call, idi("Padrao")); il.Emit(OpCodes.Call, Tipo("SaveDataBase").Methods.Single(m => m.Name == "GetInt" && m.Parameters.Count == 2)); il.Emit(OpCodes.Ret); });
            { var ld2 = Metodo(Tipo("DatabaseManager"), "LoadDatabase").Body.Instructions; ld2.Single(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "IdiomaInicial").Operand = idi("Inicial"); }

            var ui = Tipo("Fan.UI.TitleLanguageUIController"); Func<string, FieldDefinition> cu = n => ui.Fields.Single(f => f.Name == n);
            Corpo(Metodo(ui, "get_windowController"), il => {
                Action<string> dev = n => { il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldfld, cu(n)); il.Emit(OpCodes.Ret); };
                var voz = Metodo(Tipo("GameOption"), "IsEnableVoice"); var normal = Instruction.Create(OpCodes.Call, voz); var sem1 = Instruction.Create(OpCodes.Nop); var sem2 = Instruction.Create(OpCodes.Nop);
                il.Emit(OpCodes.Call, idi("Tem")); il.Emit(OpCodes.Brfalse, normal); il.Emit(OpCodes.Call, voz); il.Emit(OpCodes.Brfalse, sem1); dev("windowControllerWithVoiceMultiLanguage"); il.Append(sem1); dev("windowControllerWithoutVoiceMultiLanguage");
                il.Append(normal); il.Emit(OpCodes.Brfalse, sem2); dev("windowControllerWithVoice"); il.Append(sem2); dev("windowControllerWithoutVoice");
            });
            var jan = Tipo("Fan.UI.TitleLanguageWindowController");
            { var i = Metodo(jan, "Start").Body.Instructions.Single(x => x.Operand is MethodReference && ((MethodReference)x.Operand).Name == "Init" && ((MethodReference)x.Operand).DeclaringType.Name == "BaseDropdown"); i.OpCode = OpCodes.Call; i.Operand = idi("Preparar"); }
            { var m = jan.Methods.Single(x => x.Name.StartsWith("<Start>b__") && x.Parameters.Count == 1 && x.Parameters[0].ParameterType.MetadataType == MetadataType.Int32); var i = m.Body.Instructions.First(x => x.OpCode == OpCodes.Ldarg_1); m.Body.Instructions.Insert(m.Body.Instructions.IndexOf(i) + 1, Instruction.Create(OpCodes.Call, idi("DeIndice"))); }
            { var sd = Metodo(jan, "SetDefault").Body.Instructions; sd.Insert(sd.IndexOf(sd.Single(x => x.Operand is MethodReference && ((MethodReference)x.Operand).Name == "Dropdown_SetValueWithoutNotify")), Instruction.Create(OpCodes.Call, idi("ParaIndice"))); }
        // A linha da lista veio com os botoes esquerda/direita copiados dos toggles; no menu de configuracao as listas usam ([A, sem repetir, Click], -1, "").
        {
            Func<TypeReference, string, TypeReference, TypeReference[], MethodReference> deLista = (l, n, r, ps) => { var gt = ((GenericInstanceType)l).ElementType; var q = new MethodReference(n, r ?? gt.GenericParameters[0], l) { HasThis = true }; foreach (var p in ps) q.Parameters.Add(new ParameterDefinition(p)); return q; };
            Func<string, string, FieldDefinition> cp = (t, n) => Tipo(t).Fields.Single(f => f.Name == n); var i4 = mod.TypeSystem.Int32; var semP = new TypeReference[0]; var umI = new TypeReference[] { i4 };
            var fGrupos = cp("Fan.UI.UIGroup", "selectableUIGroupList"); var fListas = cp("Fan.UI.SelectableUIGroup", "customContentsSelectButtonList"); var tBL = Tipo("Fan.UI.SelectableUIGroup/InputButtonList"); var tBI = Tipo("Fan.UI.SelectableUIGroup/InputButtonInfo"); var fBot = tBL.Fields.Single(f => f.Name == "buttonTypeList");
            var fl = new MethodDefinition("FantasianLista", Mono.Cecil.MethodAttributes.Private | Mono.Cecil.MethodAttributes.HideBySig, mod.TypeSystem.Void); jan.Methods.Add(fl);
            Corpo(fl, il => {
                var i0 = new VariableDefinition(i4); var g = new VariableDefinition(Tipo("Fan.UI.SelectableUIGroup")); var b = new VariableDefinition(tBL); var x = new VariableDefinition(tBI); foreach (var v in new[] { i0, g, b, x }) il.Body.Variables.Add(v); il.Body.InitLocals = true;
                var teste = Instruction.Create(OpCodes.Ldloc, i0); var laco = Instruction.Create(OpCodes.Ldarg_0); var prox = Instruction.Create(OpCodes.Ldloc, i0); var corta = Instruction.Create(OpCodes.Ldloc, b); var conta = Instruction.Create(OpCodes.Ldloc, b);
                Action grupos = () => { il.Emit(OpCodes.Ldfld, cp("Fan.UI.TitleLanguageWindowController", "languageWindowUIGroup")); il.Emit(OpCodes.Ldfld, fGrupos); };
                il.Emit(OpCodes.Br, teste);
                il.Append(laco); grupos(); il.Emit(OpCodes.Ldloc, i0); il.Emit(OpCodes.Callvirt, deLista(fGrupos.FieldType, "get_Item", null, umI)); il.Emit(OpCodes.Stloc, g);
                il.Emit(OpCodes.Ldloc, g); il.Emit(OpCodes.Ldfld, fListas); il.Emit(OpCodes.Callvirt, deLista(fListas.FieldType, "get_Count", i4, semP)); il.Emit(OpCodes.Brfalse, prox);
                il.Emit(OpCodes.Ldloc, g); il.Emit(OpCodes.Ldfld, fListas); il.Emit(OpCodes.Ldc_I4_0); il.Emit(OpCodes.Callvirt, deLista(fListas.FieldType, "get_Item", null, umI)); il.Emit(OpCodes.Stloc, b);
                il.Emit(OpCodes.Ldloc, b); il.Emit(OpCodes.Ldc_I4_M1); il.Emit(OpCodes.Stfld, tBL.Fields.Single(f => f.Name == "showKeyAssignUIType")); il.Emit(OpCodes.Ldloc, b); il.Emit(OpCodes.Ldstr, ""); il.Emit(OpCodes.Stfld, tBL.Fields.Single(f => f.Name == "showMessageId"));
                il.Emit(OpCodes.Br, conta);
                il.Append(corta); il.Emit(OpCodes.Ldfld, fBot); il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Callvirt, deLista(fBot.FieldType, "RemoveAt", mod.TypeSystem.Void, umI));
                il.Append(conta); il.Emit(OpCodes.Ldfld, fBot); il.Emit(OpCodes.Callvirt, deLista(fBot.FieldType, "get_Count", i4, semP)); il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Bgt, corta);
                il.Emit(OpCodes.Ldloc, b); il.Emit(OpCodes.Ldfld, fBot); il.Emit(OpCodes.Ldc_I4_0); il.Emit(OpCodes.Callvirt, deLista(fBot.FieldType, "get_Item", null, umI)); il.Emit(OpCodes.Stloc, x);
                Action<string, int> poeI = (n, v) => { il.Emit(OpCodes.Ldloc, x); il.Emit(OpCodes.Ldc_I4, v); il.Emit(OpCodes.Stfld, tBI.Fields.Single(f => f.Name == n)); }; poeI("inputButtonType", 0); poeI("enableRepeat", 0); poeI("inputEventType", 2);     // A, Click
                il.Append(prox); il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Add); il.Emit(OpCodes.Stloc, i0);
                il.Append(teste); il.Emit(OpCodes.Ldarg_0); grupos(); il.Emit(OpCodes.Callvirt, deLista(fGrupos.FieldType, "get_Count", i4, semP)); il.Emit(OpCodes.Blt, laco); il.Emit(OpCodes.Ret);
            });
            var st = Metodo(jan, "Start").Body.Instructions; int ip = st.IndexOf(st.Single(x => x.Operand is MethodReference && ((MethodReference)x.Operand).Name == "Preparar")); st.Insert(ip + 1, Instruction.Create(OpCodes.Ldarg_0)); st.Insert(ip + 2, Instruction.Create(OpCodes.Call, fl));
        }
        // 6r. Valor ao lado do controle deslizante: o aviso de mudanca chega com 99,99994 no lugar de 100. O texto passa a sair do valor guardado e, nos inteiros sem formato, como numero inteiro.
        {
            var bs = Tipo("FanSystem.UI.BaseSlider"); var av = bs.Methods.Single(m => m.Name == "<Awake>b__20_0").Body.Instructions; var bt = Tipo("FanSystem.UI.BaseText");
            var sld = res.Resolve(new AssemblyNameReference("UnityEngine.UI", new Version(0, 0, 0, 0))).MainModule.GetType("UnityEngine.UI.Slider"); Func<string, MethodReference> ds = n => mod.ImportReference(sld.Methods.Single(m => m.Name == n));
            Func<string, FieldDefinition> fb = n => bs.Fields.Single(f => f.Name == n); var sd2 = av.Single(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "SetDouble"); var depoisT = av[av.IndexOf(sd2) + 1]; var velho = av[0];
            var arg = av.Single(i => i.OpCode == OpCodes.Ldarg_1); int ia = av.IndexOf(arg); arg.OpCode = OpCodes.Ldarg_0; av.Insert(ia + 1, Instruction.Create(OpCodes.Callvirt, ds("get_value")));
            var nulo = Metodo(bt, "SetDouble").Body.Instructions.Select(i => i.Operand as MethodReference).First(r => r != null && r.Name == "IsNullOrEmpty"); int pz = 0;
            foreach (var i in new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Callvirt, ds("get_wholeNumbers")), Instruction.Create(OpCodes.Brfalse, velho), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, fb("valueTextFormat")), Instruction.Create(OpCodes.Call, nulo), Instruction.Create(OpCodes.Brfalse, velho),
                Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, fb("showValueText")), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Callvirt, ds("get_value")), Instruction.Create(OpCodes.Call, idi("Inteiro")), Instruction.Create(OpCodes.Callvirt, Metodo(bt, "SetLong")), Instruction.Create(OpCodes.Br, depoisT) }) av.Insert(pz++, i);
        }
        log.Add("idiomas extras ligados");
    }

    static int Main(string[] a) {
        bool vita = a[2] == "psp2";
        var res = new DefaultAssemblyResolver();
        foreach (var d in res.GetSearchDirectories()) res.RemoveSearchDirectory(d);
        foreach (var d in a.Skip(4)) res.AddSearchDirectory(d);
        var asm = AssemblyDefinition.ReadAssembly(a[0], new ReaderParameters { AssemblyResolver = res });
        mod = asm.MainModule;
        Func<string, string, MethodReference> compat = (t, m) => mod.ImportReference(
            res.Resolve(new AssemblyNameReference("Fantasian.UnityCompat", new Version(0, 0, 0, 0))).MainModule.GetType(t).Methods.Single(x => x.Name == m));

        // 1. Modulos do jogo: os mesmos do alvo "Editor" dele (conquistas em arquivo, save local), sem Steam.
        var editor = Tipo("plugin.gameutility.EditorTargetModule").Methods.Single(m => m.IsConstructor && !m.IsStatic);
        Corpo(Metodo(Tipo("plugin.gameutility.TargetModule"), "Create"), il => { il.Emit(OpCodes.Newobj, editor); il.Emit(OpCodes.Ret); });

        // 2. SteamManager continua existindo (a cena pode ter o componente), sempre "nao inicializado";
        //    so AppDelegate deixa de encerrar o jogo por isso. O bonus de pre-venda fica desligado.
        var steam = Tipo("SteamManager");
        foreach (var m in steam.Methods.Where(m => m.HasBody && !m.IsConstructor && m.Name != "InitOnPlayMode").ToList()) Padrao(m);
        steam.Methods.Remove(Metodo(steam, "SteamAPIDebugTextHook"));
        steam.Fields.Remove(steam.Fields.Single(f => f.Name == "m_SteamAPIWarningMessageHook"));
        int saidas = 0;
        var app = Tipo("AppDelegate");
        foreach (var t in new[] { app }.Concat(app.NestedTypes)) foreach (var m in t.Methods.Where(m => m.HasBody)) foreach (var i in m.Body.Instructions) {
            var r = i.Operand as MethodReference;
            if (r != null && r.DeclaringType.FullName == "SteamManager" && r.Name == "get_Initialized") { i.OpCode = OpCodes.Ldc_I4_1; i.Operand = null; saidas++; }
        }
        if (saidas != 2) throw new Exception("AppDelegate: esperava 2 consultas ao SteamManager, achei " + saidas);
        log.Add("AppDelegate: 2 consultas ao SteamManager removidas");
        var bonus = Tipo("PreOrderBonusChecker").NestedTypes.Single(t => t.Name.StartsWith("<CheckPreOderBonus>"));
        Corpo(Metodo(bonus, "MoveNext"), il => { il.Emit(OpCodes.Ldc_I4_0); il.Emit(OpCodes.Ret); });
        Padrao(Metodo(Tipo("Fan.UI.PurchaseWindowController"), "OpenShopPage"));

        // 3. Save.
        var pasta = compat("Fantasian.Compat.Plataforma", "PastaDeSave");
        Corpo(Metodo(Tipo("plugin.gameutility.LocalSaveRecordModule"), "GetSteamSaveDataPath"), il => { il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, pasta); il.Emit(OpCodes.Ret); });

        // 4. Controle: sem o prefab do Rewired; ReInput e Player vem de Fantasian.Controles.dll.
        var ctor = Tipo("plugin.gameutility.RewiredGameControllerModule").Methods.Single(m => m.IsConstructor && !m.IsStatic);
        var ins = ctor.Body.Instructions; int k = ins.ToList().FindIndex(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "get_persistent");
        if (k < 0 || ins[k + 1].OpCode != OpCodes.Ldfld || !((MethodReference)ins[k + 2].Operand).Name.StartsWith("Instantiate") || ins[k + 3].OpCode != OpCodes.Pop) throw new Exception("RewiredGameControllerModule: sequencia do prefab mudou");
        for (int n = 0; n < 4; n++) ins.RemoveAt(k);
        log.Add("RewiredGameControllerModule: prefab do Rewired nao e mais instanciado");

        // 5. Tipos que saem. ExcelDataReader e ferramenta de desenvolvimento: ninguem no jogo chama, e exigiria System.IO.Compression/System.Data.
        Func<string, bool> sai = n => n.StartsWith("Rewired.") || n == "RewiredTest" || n.StartsWith("ExcelDataReader.") || n.StartsWith("plugin.gameutility.Steam.") || n.StartsWith("plugin.gameutility.AppleArcade.");
        var fora = mod.Types.Where(t => sai(t.FullName)).ToList();
        foreach (var t in fora) { mod.Types.Remove(t); log.Add("tipo removido: " + t.FullName); }

        // 6. SLua: o assembly mudou de nome e o binding procura os wrappers por ele.
        int nomes = 0;
        foreach (var t in mod.GetTypes()) if (t.Namespace == "SLua" || (t.DeclaringType != null && t.DeclaringType.Namespace == "SLua"))
            foreach (var m in t.Methods.Where(m => m.HasBody)) foreach (var i in m.Body.Instructions)
                if (i.OpCode == OpCodes.Ldstr && (string)i.Operand == "Assembly-CSharp") { i.Operand = "Fantasian.Game"; nomes++; log.Add("Assembly-CSharp -> Fantasian.Game em " + m.FullName); }
        if (nomes == 0) throw new Exception("SLua: nome do assembly nao encontrado");
        if (vita) {
            var interno = new ModuleReference("__Internal"); int p = 0;
            foreach (var t in mod.GetTypes()) foreach (var m in t.Methods.Where(m => m.IsPInvokeImpl && m.PInvokeInfo != null && m.PInvokeInfo.Module.Name == "slua")) { m.PInvokeInfo.Module = interno; p++; }
            mod.ModuleReferences.Add(interno); mod.ModuleReferences.Remove(mod.ModuleReferences.Single(x => x.Name == "slua"));
            log.Add("P/Invokes slua -> __Internal: " + p);
        }

        // 6b. EditableSerializedDictionary guarda ListEntry[] (generico aninhado), que a 2018 nao serializa.
        //     SerializedDictionary, tambem do jogo, guarda List<TKey> e List<TValue>, que ela serializa.
        //     O conversor de dados grava os dicionarios nesse formato (primeira chave vence, como no TryAdd original).
        const string EDIT = "App.Scripts.Common.Utilities.EditableSerializedDictionary`2";
        var ser = Tipo("FanSystem.Utility.SerializedDictionary`2"); int dic = 0;
        Func<TypeReference, TypeReference> troca = t => {
            var g = t as GenericInstanceType; if (g == null || g.ElementType.FullName != EDIT) return null;
            var n = new GenericInstanceType(ser); foreach (var x in g.GenericArguments) n.GenericArguments.Add(x); return n;
        };
        foreach (var t in mod.GetTypes().Where(t => t.FullName != EDIT && (t.DeclaringType == null || t.DeclaringType.FullName != EDIT))) {
            if (t.BaseType != null) { var n = troca(t.BaseType); if (n != null) { t.BaseType = n; dic++; log.Add("dicionario: " + t.FullName + " -> SerializedDictionary"); } }
            foreach (var m in t.Methods.Where(m => m.HasBody)) foreach (var i in m.Body.Instructions) {
                var r = i.Operand as MethodReference; if (r == null) continue; var n = troca(r.DeclaringType); if (n == null) continue;
                if (r.Name != ".ctor") throw new Exception("uso inesperado de " + r.FullName);
                r.DeclaringType = n;
            }
        }
        if (dic == 0) throw new Exception("EditableSerializedDictionary sem uso?");
        mod.Types.Remove(Tipo(EDIT));

        // 6d. Nome proprio para o player de video: a engine de PC ja tem um UnityEngine.Video.VideoPlayer nativo.
        foreach (var t in mod.GetTypeReferences().Where(t => t.Scope.Name == "Fantasian.UnityCompat" && t.Namespace == "UnityEngine.Video")) t.Namespace = "Fantasian.Video";

        // 6c. Assinatura do port no menu, ao lado oposto da versao do jogo (Fantasian.Port.cs).
        {
            var m = Tipo("Fan.UI.TitleUIController").Methods.Single(x => x.HasBody && x.Body.Instructions.Any(i => i.Operand is FieldReference && ((FieldReference)i.Operand).Name == "versionText"));
            var ci = m.Body.Instructions; int n = ci.ToList().FindIndex(i => i.Operand is FieldReference && ((FieldReference)i.Operand).Name == "versionText");
            var campo = (FieldReference)ci[n].Operand; while (!(ci[n].Operand is MethodReference && ((MethodReference)ci[n].Operand).Name == "SetText")) n++;
            var dllCompat = res.Resolve(new AssemblyNameReference("Fantasian.UnityCompat", new Version(0, 0, 0, 0)));
            var assinar = mod.ImportReference(dllCompat.MainModule.GetType("Fantasian.Port.PortInfo").Methods.Single(x => x.Name == "Assinar"));
            ci.Insert(n + 1, Instruction.Create(OpCodes.Ldarg_0)); ci.Insert(n + 2, Instruction.Create(OpCodes.Ldfld, campo)); ci.Insert(n + 3, Instruction.Create(OpCodes.Call, assinar));
            log.Add("assinatura do port em " + m.FullName);
        }

        // 6e. Indice de bundles compacto (Fantasian.Pacotes.cs): so os bundles usados viram objeto.
        {
            var pit = Tipo("PackIdTable"); var bd = pit.NestedTypes.Single(t => t.Name == "BundleData");
            var tab = pit.Fields.Single(f => f.Name == "table"); var ini = Metodo(pit, "Initialize"); var get = Metodo(pit, "GetBundleData");
            var novaTab = (MethodReference)ini.Body.Instructions.First(i => i.OpCode == OpCodes.Newobj).Operand;
            var tenta = (MethodReference)get.Body.Instructions.First(i => i.Operand is MethodReference).Operand;
            var poe = (MethodReference)ini.Body.Instructions.First(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "Add").Operand;
            Func<string, FieldDefinition> campo = n => bd.Fields.Single(f => f.Name == n);
            Corpo(ini, il => { il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Newobj, novaTab); il.Emit(OpCodes.Stfld, tab); il.Emit(OpCodes.Ret); });
            Corpo(get, il => {
                var d = new VariableDefinition(bd); var n = new VariableDefinition(mod.TypeSystem.Int32); il.Body.Variables.Add(d); il.Body.Variables.Add(n); il.Body.InitLocals = true;
                var procura = Instruction.Create(OpCodes.Ldarg_1); var monta = Instruction.Create(OpCodes.Newobj, bd.Methods.Single(m => m.IsConstructor));
                il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldfld, tab); il.Emit(OpCodes.Ldarg_1); il.Emit(OpCodes.Ldloca, d); il.Emit(OpCodes.Callvirt, tenta); il.Emit(OpCodes.Brfalse, procura);
                il.Emit(OpCodes.Ldloc, d); il.Emit(OpCodes.Ret);
                il.Append(procura); il.Emit(OpCodes.Call, compat("Fantasian.Compat.Pacotes", "Indice")); il.Emit(OpCodes.Stloc, n);
                il.Emit(OpCodes.Ldloc, n); il.Emit(OpCodes.Ldc_I4_0); il.Emit(OpCodes.Bge, monta); il.Emit(OpCodes.Ldnull); il.Emit(OpCodes.Ret);
                il.Append(monta); il.Emit(OpCodes.Stloc, d);
                il.Emit(OpCodes.Ldloc, d); il.Emit(OpCodes.Ldarg_1); il.Emit(OpCodes.Stfld, campo("assetBundleName"));
                il.Emit(OpCodes.Ldloc, d); il.Emit(OpCodes.Ldstr, "packA"); il.Emit(OpCodes.Stfld, campo("packId"));
                il.Emit(OpCodes.Ldloc, d); il.Emit(OpCodes.Ldloc, n); il.Emit(OpCodes.Call, compat("Fantasian.Compat.Pacotes", "Dependencias")); il.Emit(OpCodes.Stfld, campo("dependency"));
                il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldfld, tab); il.Emit(OpCodes.Ldarg_1); il.Emit(OpCodes.Ldloc, d); il.Emit(OpCodes.Callvirt, poe);
                il.Emit(OpCodes.Ldloc, d); il.Emit(OpCodes.Ret);
            });
        }

        // 6g. Vozes e volumes compactos (Fantasian.Sons.cs). SoundInfo/SoundTuneInfo so nascem quando o som toca.
        {
            var strT = mod.TypeSystem.String;
            Func<string, string, string, MethodDefinition> criar = (tabela, info, nome) => {
                var t = Tipo(tabela); var m = new MethodDefinition(nome, Mono.Cecil.MethodAttributes.Public | Mono.Cecil.MethodAttributes.HideBySig, Tipo(info)); m.Parameters.Add(new ParameterDefinition("id", ParameterAttributes.None, strT)); t.Methods.Add(m); return m;
            };
            var idc = Tipo("InfoBase").Fields.Single(f => f.Name == "id"); var si = Tipo("SoundInfo"); var ti = Tipo("SoundTuneInfo");
            Func<TypeDefinition, string, FieldDefinition> cp = (t, n) => t.Fields.Single(f => f.Name == n);
            var chamadas = mod.GetTypes().SelectMany(t => t.Methods).Where(m => m.HasBody).SelectMany(m => m.Body.Instructions).Where(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "Find").ToList();
            var fs = chamadas.Where(i => ((MethodReference)i.Operand).DeclaringType.FullName == "TableBase`1<SoundInfo>").ToList();
            var ft = chamadas.Where(i => ((MethodReference)i.Operand).DeclaringType.FullName == "TableBase`1<SoundTuneInfo>").ToList();
            var baseFind = (MethodReference)fs[0].Operand;
            var a1 = criar("SoundInfoTable", "SoundInfo", "Achar");
            Corpo(a1, il => {
                var r = new VariableDefinition(si); var c = new VariableDefinition(strT); il.Body.Variables.Add(r); il.Body.Variables.Add(c); il.Body.InitLocals = true;
                var voz = Instruction.Create(OpCodes.Ldarg_1); var nova = Instruction.Create(OpCodes.Newobj, si.Methods.Single(m => m.IsConstructor));
                il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldarg_1); il.Emit(OpCodes.Call, baseFind); il.Emit(OpCodes.Stloc, r); il.Emit(OpCodes.Ldloc, r); il.Emit(OpCodes.Brfalse, voz); il.Emit(OpCodes.Ldloc, r); il.Emit(OpCodes.Ret);
                il.Append(voz); il.Emit(OpCodes.Call, compat("Fantasian.Compat.Sons", "Voz")); il.Emit(OpCodes.Stloc, c); il.Emit(OpCodes.Ldloc, c); il.Emit(OpCodes.Brtrue, nova); il.Emit(OpCodes.Ldnull); il.Emit(OpCodes.Ret);
                il.Append(nova); il.Emit(OpCodes.Stloc, r);
                Action<string, Action> poe = (campo, valor) => { il.Emit(OpCodes.Ldloc, r); valor(); il.Emit(OpCodes.Stfld, campo == "id" ? idc : cp(si, campo)); };
                poe("id", () => il.Emit(OpCodes.Ldarg_1)); poe("name", () => il.Emit(OpCodes.Ldstr, "")); poe("path", () => il.Emit(OpCodes.Ldloc, c)); poe("type", () => il.Emit(OpCodes.Ldc_I4_3)); poe("seCategory", () => il.Emit(OpCodes.Ldc_I4_3));
                poe("sheet", () => il.Emit(OpCodes.Ldstr, "Voice")); poe("links", () => { il.Emit(OpCodes.Ldc_I4_0); il.Emit(OpCodes.Newarr, strT); });
                il.Emit(OpCodes.Ldloc, r); il.Emit(OpCodes.Ret);
            });
            var a2 = criar("SoundTuneInfoTable", "SoundTuneInfo", "Achar"); var valor2 = compat("Fantasian.Compat.Sons", "Valor");
            Corpo(a2, il => {
                var r = new VariableDefinition(ti); var k2 = new VariableDefinition(mod.TypeSystem.Int32); il.Body.Variables.Add(r); il.Body.Variables.Add(k2); il.Body.InitLocals = true;
                var nova = Instruction.Create(OpCodes.Newobj, ti.Methods.Single(m => m.IsConstructor));
                il.Emit(OpCodes.Ldarg_1); il.Emit(OpCodes.Call, compat("Fantasian.Compat.Sons", "Volume")); il.Emit(OpCodes.Stloc, k2); il.Emit(OpCodes.Ldloc, k2); il.Emit(OpCodes.Ldc_I4_0); il.Emit(OpCodes.Bge, nova); il.Emit(OpCodes.Ldnull); il.Emit(OpCodes.Ret);
                il.Append(nova); il.Emit(OpCodes.Stloc, r); il.Emit(OpCodes.Ldloc, r); il.Emit(OpCodes.Ldarg_1); il.Emit(OpCodes.Stfld, idc);
                var cs = new[] { "volume", "pitchMin", "pitchMax" };
                for (int q = 0; q < 3; q++) { il.Emit(OpCodes.Ldloc, r); il.Emit(OpCodes.Ldloc, k2); il.Emit(OpCodes.Ldc_I4, q); il.Emit(OpCodes.Add); il.Emit(OpCodes.Call, valor2); il.Emit(OpCodes.Stfld, cp(ti, cs[q])); }
                il.Emit(OpCodes.Ldloc, r); il.Emit(OpCodes.Ret);
            });
            foreach (var i in fs) i.Operand = a1; foreach (var i in ft) i.Operand = a2;
            log.Add("sons compactos: " + fs.Count + " buscas de som, " + ft.Count + " de volume");
        }

        // 6h. O jogo carrega o catalogo japones e logo troca pelo idioma das opcoes; comecar pelo provavel evita ~10 MB de ida e volta.
        {
            var ld = Metodo(Tipo("DatabaseManager"), "LoadDatabase"); var ci = ld.Body.Instructions; int n = ci.ToList().FindIndex(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "SetLanguageType");
            if (ci[n - 1].OpCode != OpCodes.Ldc_I4_0) throw new Exception("SetLanguageType(0) mudou");
            ci[n - 1].OpCode = OpCodes.Call; ci[n - 1].Operand = compat("Fantasian.Compat.Plataforma", "IdiomaInicial");
        }

        // 6i. Roteiros Lua fora dos AssetBundles (Fantasian.Roteiros.cs).
        {
            var abl = Tipo("assetbundle.AssetBundleLoader"); var bd = abl.NestedTypes.Single(t => t.Name == "BundleData"); var rc = bd.Fields.Single(f => f.Name == "_refCount"); var tab = abl.Fields.Single(f => f.Name == "_bundleTable");
            var virt = compat("Fantasian.Compat.Roteiros", "Virtual"); var ler = compat("Fantasian.Compat.Roteiros", "Ler");
            var lb = Metodo(abl, "loadBundle"); Func<string, MethodReference> doDic = n => lb.Body.Instructions.Select(i => i.Operand as MethodReference).First(r => r != null && r.Name == n && r.DeclaringType.Name.StartsWith("Dictionary"));
            var tenta = doDic("TryGetValue"); var poe = doDic("Add"); var tem = Metodo(abl, "CheckValid").Body.Instructions.Select(i => i.Operand as MethodReference).First(r => r != null && r.Name == "ContainsKey");
            var cv = new MethodDefinition("carregarVirtual", Mono.Cecil.MethodAttributes.Private | Mono.Cecil.MethodAttributes.Static | Mono.Cecil.MethodAttributes.HideBySig, mod.TypeSystem.Void); cv.Parameters.Add(new ParameterDefinition("nome", ParameterAttributes.None, mod.TypeSystem.String)); abl.Methods.Add(cv);
            Corpo(cv, il => {
                var v = new VariableDefinition(bd); il.Body.Variables.Add(v); il.Body.InitLocals = true; var novo = Instruction.Create(OpCodes.Newobj, bd.Methods.Single(m => m.IsConstructor));
                il.Emit(OpCodes.Ldsfld, tab); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldloca, v); il.Emit(OpCodes.Callvirt, tenta); il.Emit(OpCodes.Brfalse, novo);
                il.Emit(OpCodes.Ldloc, v); il.Emit(OpCodes.Ldloc, v); il.Emit(OpCodes.Ldfld, rc); il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Add); il.Emit(OpCodes.Stfld, rc); il.Emit(OpCodes.Ret);
                il.Append(novo); il.Emit(OpCodes.Stloc, v); il.Emit(OpCodes.Ldloc, v); il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Stfld, rc);
                il.Emit(OpCodes.Ldsfld, tab); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldloc, v); il.Emit(OpCodes.Callvirt, poe); il.Emit(OpCodes.Ret);
            });
            Action<MethodDefinition, int, Instruction, Instruction[]> desvio = (m, onde, nome, faz) => {
                var ci = m.Body.Instructions; var segue = ci[onde]; int k2 = onde;
                foreach (var i in new[] { nome, Instruction.Create(OpCodes.Call, virt), Instruction.Create(OpCodes.Brfalse, segue) }.Concat(faz)) ci.Insert(k2++, i);
            };
            foreach (var n in new[] { "loadBundle", "loadBundleAsync" }) desvio(Metodo(abl, n), 0, Instruction.Create(OpCodes.Ldarg_0), new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Call, cv), Instruction.Create(OpCodes.Ret) });
            desvio(Metodo(abl, "checkLoaded"), 0, Instruction.Create(OpCodes.Ldarg_0), new[] { Instruction.Create(OpCodes.Ldsfld, tab), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Callvirt, tem), Instruction.Create(OpCodes.Ret) });
            var ga = Metodo(abl, "GetAsset"); if (ga.Body.Instructions[2].OpCode != OpCodes.Stloc_0) throw new Exception("GetAsset mudou");
            desvio(ga, 3, Instruction.Create(OpCodes.Ldloc_0), new[] { Instruction.Create(OpCodes.Ldloc_0), Instruction.Create(OpCodes.Call, ler), Instruction.Create(OpCodes.Unbox_Any, ga.GenericParameters[0]), Instruction.Create(OpCodes.Ret) });
        }

        // 6j. Efeitos de campo e batalha sob demanda (Fantasian.Efeitos.cs): estado 3 = nome conhecido, clipe so quando tocar.
        if (vita) {
            var sci = Tipo("SoundCacheItem"); var est = sci.Fields.Single(f => f.Name == "loadState"); var cam = sci.Fields.Single(f => f.Name == "loadAudioPath");
            var la = Metodo(sci, "LoadAsync"); var ci = la.Body.Instructions; int n = ci.ToList().FindIndex(i => i.OpCode == OpCodes.Stfld && ((FieldReference)i.Operand).Name == "loadState") - 2;
            if (ci[n].OpCode != OpCodes.Ldarg_0 || ci[n + 1].OpCode != OpCodes.Ldc_I4_1) throw new Exception("SoundCacheItem.LoadAsync mudou");
            var segue = ci[n]; var abt = Tipo("AssetBundleTools"); var caminho = la.Body.Variables[1];
            foreach (var i in new[] {
                Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Call, Metodo(sci, "get_info")), Instruction.Create(OpCodes.Ldfld, Tipo("SoundInfo").Fields.Single(f => f.Name == "loadCategory")), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Call, Metodo(sci, "get_info")), Instruction.Create(OpCodes.Ldfld, Tipo("InfoBase").Fields.Single(f => f.Name == "id")), Instruction.Create(OpCodes.Call, compat("Fantasian.Compat.Efeitos", "SobDemanda")), Instruction.Create(OpCodes.Brfalse, segue),
                Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldc_I4_3), Instruction.Create(OpCodes.Stfld, est),
                Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldloc, caminho), Instruction.Create(OpCodes.Call, Metodo(abt, "GetAssetBundleName")), Instruction.Create(OpCodes.Ldstr, "packA"), Instruction.Create(OpCodes.Call, Metodo(abt, "MakeAssetBundlePath")), Instruction.Create(OpCodes.Stfld, cam),
                Instruction.Create(OpCodes.Ret) }) ci.Insert(n++, i);
            var gc = Metodo(sci, "get_clip"); var g0 = gc.Body.Instructions[0]; int k3 = 0;
            foreach (var i in new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, est), Instruction.Create(OpCodes.Ldc_I4_3), Instruction.Create(OpCodes.Bne_Un, g0), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, cam), Instruction.Create(OpCodes.Call, compat("Fantasian.Compat.Efeitos", "Pegar")), Instruction.Create(OpCodes.Ret) }) gc.Body.Instructions.Insert(k3++, i);
            var ul = Metodo(sci, "Unload"); var u0 = ul.Body.Instructions[0]; k3 = 0;
            foreach (var i in new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, est), Instruction.Create(OpCodes.Ldc_I4_3), Instruction.Create(OpCodes.Bne_Un, u0), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldc_I4_0), Instruction.Create(OpCodes.Stfld, est), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldnull), Instruction.Create(OpCodes.Stfld, cam), Instruction.Create(OpCodes.Ret) }) ul.Body.Instructions.Insert(k3++, i);
        }

        // 6l. Bundles dentro de dadosN.pak (Fantasian.Arquivo.cs).
        if (vita) {
            var car = compat("Fantasian.Compat.Arquivo", "Carregar"); var cara = compat("Fantasian.Compat.Arquivo", "CarregarAsync"); int nt = 0;
            foreach (var t in mod.GetTypes()) foreach (var m in t.Methods.Where(x => x.HasBody)) foreach (var i in m.Body.Instructions) {
                var lf = i.Operand as MethodReference; if (lf == null || lf.DeclaringType.FullName != "UnityEngine.AssetBundle" || lf.Parameters.Count != 1) continue;
                if (lf.Name == "LoadFromFile") { i.Operand = car; nt++; } else if (lf.Name == "LoadFromFileAsync") { i.Operand = cara; nt++; }
            }
            if (nt != 4) throw new Exception("LoadFromFile: esperava 4, achei " + nt);
        }

        // 6m. pushcsfunction: uma funcao embrulhada por metodo do C#, em vez de uma por metodo e por roteiro.
        if (vita) {
            var ls = Tipo("SLua.LuaState"); var pcs = Metodo(ls, "pushcsfunction"); var ref0 = pcs.Body.Instructions.Single(i => i.OpCode == OpCodes.Ldfld).Operand; var get0 = pcs.Body.Instructions.First(i => i.OpCode == OpCodes.Call).Operand;
            var ptr = Metodo(Tipo("SLua.LuaDLL"), "lua_pushcfunction").Body.Instructions.First(i => i.OpCode == OpCodes.Call).Operand; if (!ptr.ToString().Contains("GetFunctionPointerForDelegate")) throw new Exception("lua_pushcfunction mudou");
            var b0 = pcs.Body.Instructions; b0.Clear();
            foreach (var i in new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldarg_1), Instruction.Create(OpCodes.Call, (MethodReference)ptr), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Call, (MethodReference)get0),
                Instruction.Create(OpCodes.Ldfld, (FieldReference)ref0), Instruction.Create(OpCodes.Call, compat("Fantasian.Compat.LuaVita", "FantasianFuncaoCS")), Instruction.Create(OpCodes.Ret) }) b0.Add(i);
        }

        // 6p. Um delegate LuaCSFunction por metodo: os wrappers do SLua criavam todos de novo a cada roteiro (62 mil numa cidade).
        if (vita) {
            var df = Tipo("SLua.LuaCSFunction"); var ctorF = df.Methods.Single(m => m.IsConstructor); var dono = Tipo("SLua.LuaObject"); var ip = mod.TypeSystem.IntPtr; int nd = 0;
            var tcg = dono.Methods.Concat(mod.GetTypes().SelectMany(t => t.Methods)).Where(m => m.HasBody).SelectMany(m => m.Body.Instructions).Select(i => i.Operand).OfType<MethodReference>().First(r => r.DeclaringType.FullName.StartsWith("System.Collections.Generic.Dictionary`2<") && r.Name == "TryGetValue");
            var gd = ((GenericInstanceType)tcg.DeclaringType).ElementType; var dicF = new GenericInstanceType(gd); dicF.GenericArguments.Add(ip); dicF.GenericArguments.Add(df);
            Func<string, bool, TypeReference, TypeReference[], MethodReference> M = (n, inst, ret, ps) => { var r = new MethodReference(n, ret, dicF) { HasThis = inst }; foreach (var q in ps) r.Parameters.Add(new ParameterDefinition(q)); return r; };
            var chave = gd.GenericParameters[0]; var valor = gd.GenericParameters[1];
            var campo = new FieldDefinition("fantasianFuncoes", FieldAttributes.Static | FieldAttributes.Public, dicF); dono.Fields.Add(campo);
            var fn = new MethodDefinition("FantasianFuncao", MethodAttributes.Static | MethodAttributes.Public | MethodAttributes.HideBySig, df); fn.Parameters.Add(new ParameterDefinition("p", ParameterAttributes.None, ip)); fn.Body.InitLocals = true;
            var v = new VariableDefinition(df); fn.Body.Variables.Add(v); var il = fn.Body.GetILProcessor(); var tem = il.Create(OpCodes.Ldsfld, campo); var fim = il.Create(OpCodes.Ldloc_0);
            il.Emit(OpCodes.Ldsfld, campo); il.Emit(OpCodes.Brtrue, tem); il.Emit(OpCodes.Newobj, M(".ctor", true, mod.TypeSystem.Void, new TypeReference[0])); il.Emit(OpCodes.Stsfld, campo);
            il.Append(tem); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldloca_S, v); il.Emit(OpCodes.Callvirt, M("TryGetValue", true, mod.TypeSystem.Boolean, new TypeReference[] { chave, new ByReferenceType(valor) })); il.Emit(OpCodes.Brtrue, fim);
            il.Emit(OpCodes.Ldnull); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Newobj, ctorF); il.Emit(OpCodes.Stloc_0); il.Emit(OpCodes.Ldsfld, campo); il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Ldloc_0); il.Emit(OpCodes.Callvirt, M("set_Item", true, mod.TypeSystem.Void, new TypeReference[] { chave, valor }));
            il.Append(fim); il.Emit(OpCodes.Ret); 
            foreach (var t in mod.GetTypes().ToArray()) foreach (var m in t.Methods.Where(x => x.HasBody).ToArray()) { var b = m.Body.Instructions; for (int i = 2; i < b.Count; i++)
                if (b[i].OpCode == OpCodes.Newobj && ((MethodReference)b[i].Operand).DeclaringType.FullName == "SLua.LuaCSFunction" && b[i - 1].OpCode == OpCodes.Ldftn && b[i - 2].OpCode == OpCodes.Ldnull) { b[i - 2].OpCode = OpCodes.Nop; b[i].OpCode = OpCodes.Call; b[i].Operand = fn; nd++; } }
            dono.Methods.Add(fn); if (nd < 1000) throw new Exception("LuaCSFunction: so " + nd); Console.WriteLine("delegates do Lua: " + nd);
        }

        // 6q. Cursor do mouse: o Vita nao tem mouse, mas cada toque o simula e a engine desenhava a seta no ponto tocado (modo de entrada "Default"). Fica sempre oculta;
        //     o ponteiro proprio do jogo para o modo mouse virtual (cursorCanvas) nao muda.
        if (vita) { var cu = Metodo(Tipo("InputSys"), "Update").Body; var ci = cu.Instructions; var gv = ci.First(i => i.OpCode == OpCodes.Call && ((MethodReference)i.Operand).Name == "get_visible" && ((MethodReference)i.Operand).DeclaringType.Name == "Cursor"); var st = gv.Previous;
            if (st.OpCode != OpCodes.Stloc_S && st.OpCode != OpCodes.Stloc) throw new Exception("InputSys.Update: cursor"); var pil = cu.GetILProcessor(); var v6 = (VariableDefinition)st.Operand; var no = st.OpCode; st.OpCode = OpCodes.Pop; st.Operand = null; pil.InsertBefore(gv, pil.Create(OpCodes.Ldc_I4_0)); pil.InsertBefore(gv, pil.Create(no, v6)); }
        if (vita) { var gcb = Metodo(Tipo("AppDelegate"), "SystemGCCollect").Body.Instructions; if (gcb.Count != 2) throw new Exception("SystemGCCollect mudou"); gcb[0].Operand = compat("Fantasian.Port.Registro", "Coletar"); int nd = 0;
            foreach (var t in mod.GetTypes()) foreach (var m in t.Methods.Where(x => x.HasBody)) foreach (var i in m.Body.Instructions) if (i.OpCode == OpCodes.Call && ((MethodReference)i.Operand).Name == "UnloadUnusedAssets") { i.Operand = compat("Fantasian.Port.Registro", "Descarregar"); nd++; }
            if (nd < 10) throw new Exception("UnloadUnusedAssets: " + nd); }

        // 6s. O registro dos tipos (1.800 funcoes, ~150 KB) e feito uma vez so; os outros roteiros recebem as mesmas tabelas (native/fantasian_slua.c, FantasianMolde).
        if (vita) { var db = Tipo("SLua.LuaSvr").Methods.Single(x => x.Name == "doBind" && x.ReturnType.MetadataType == MetadataType.Void); var mb = compat("Fantasian.Compat.LuaVita", "FantasianMolde"); var bi = db.Body.Instructions; int nr = 0;
          for (int i = bi.Count - 1; i >= 0; i--) if (bi[i].OpCode == OpCodes.Ret) { nr++; bi[i].OpCode = OpCodes.Ldarg_0; bi.Insert(i + 1, Instruction.Create(OpCodes.Ldc_I4_1)); bi.Insert(i + 2, Instruction.Create(OpCodes.Call, mb)); bi.Insert(i + 3, Instruction.Create(OpCodes.Pop)); bi.Insert(i + 4, Instruction.Create(OpCodes.Ret)); }
          var ini = bi[0]; var ks = new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldc_I4_0), Instruction.Create(OpCodes.Call, mb), Instruction.Create(OpCodes.Brfalse, ini), Instruction.Create(OpCodes.Ret) }; for (int i = 0; i < ks.Length; i++) bi.Insert(i, ks[i]);
          if (nr != 1 || !db.IsStatic) throw new Exception("doBind"); log.Add("SLua: molde do registro de tipos"); }
        // 6r. SLua procurava LuaDelegation varrendo GetExportedTypes de todos os assemblies, o que cria os metadados de execucao do jogo inteiro.
        { var gd = Tipo("SLua.ObjectCache").Methods.Single(x => x.Name == "getDelegateMethod"); var ks = gd.Body.Instructions.Single(i => i.OpCode == OpCodes.Ldstr && (string)i.Operand == "LuaDelegation"); var ch = ks.Next; if (((MethodReference)ch.Operand).Name != "getTypeInGlobal") throw new Exception("getDelegateMethod");
          var tr = ((MethodReference)ch.Operand).ReturnType; var gh = new MethodReference("GetTypeFromHandle", tr, tr); gh.Parameters.Add(new ParameterDefinition(new TypeReference("System", "RuntimeTypeHandle", mod, tr.Scope, true)));
          if (((MethodReference)ch.Operand).HasThis) throw new Exception("getTypeInGlobal nao e estatico"); ks.OpCode = OpCodes.Ldtoken; ks.Operand = Tipo("SLua.LuaDelegation"); ch.OpCode = OpCodes.Call; ch.Operand = gh; log.Add("SLua: LuaDelegation direto"); }
        // 6q. Personagens jogaveis so quando usados (Fantasian.Elenco.cs): sem a pre-carga dos 8, com carga na hora se faltar.
        if (vita) {
            foreach (var q in new[] { Metodo(Tipo("SceneLoader"), "LoadPersistentSceneBundles"), Metodo(Tipo("SceneLoader"), "UnloadPersistentSceneBundles"), Metodo(Tipo("Fan.Common.ResourceManagerUtil"), "LoadPlayerData") }) {
                var i = q.Body.Instructions.Single(x => x.OpCode == OpCodes.Ldsfld && ((FieldReference)x.Operand).Name == "PlayerIds"); i.OpCode = OpCodes.Call; i.Operand = compat("Fantasian.Compat.Elenco", "Nenhum");
            }
            var rm = Tipo("ResourceManager"); var cmr = Metodo(rm, "CreateModelResource"); var bq = cmr.Body.Instructions; var ini = bq[0]; var pap = (FieldReference)bq.First(x => x.OpCode == OpCodes.Ldfld && ((FieldReference)x.Operand).Name == "prefabAssetPath").Operand; int nq = 0;
            foreach (var i in new[] { Instruction.Create(OpCodes.Ldarg_1), Instruction.Create(OpCodes.Ldfld, pap), Instruction.Create(OpCodes.Call, Metodo(Tipo("LoaderHelper"), "CheckLoaded")), Instruction.Create(OpCodes.Brtrue, ini),
                Instruction.Create(OpCodes.Ldarg_1), Instruction.Create(OpCodes.Ldfld, pap), Instruction.Create(OpCodes.Call, compat("Fantasian.Compat.Elenco", "Faltou")), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldarg_1), Instruction.Create(OpCodes.Call, Metodo(rm, "LoadModel")) }) bq.Insert(nq++, i);
            var smc = Tipo("FieldManager").Methods.Where(m => m.Name == "StartMapChange").OrderByDescending(m => m.Parameters.Count).First(); var bs = smc.Body.Instructions; if (smc.Parameters[1].ParameterType.FullName != "System.String" || smc.Parameters[2].ParameterType.FullName != "System.String") throw new Exception("StartMapChange mudou");
            bs.Insert(0, Instruction.Create(OpCodes.Ldarg_2)); bs.Insert(1, Instruction.Create(OpCodes.Ldarg_3)); bs.Insert(2, Instruction.Create(OpCodes.Call, compat("Fantasian.Compat.Elenco", "VaiMudar")));
        }

        // 6n. Controladores de animacao comuns ate a primeira troca (Animacao, em Fantasian.Efeitos.cs).
        if (vita) {
            var mres = Tipo("ModelResource"); Func<string, MethodReference> an = n => compat("Fantasian.Compat.Animacao", n);
            Func<Instruction, bool> inst = i => i.OpCode == OpCodes.Call && i.Operand is GenericInstanceMethod && ((MethodReference)i.Operand).Name == "Instantiate" && ((GenericInstanceMethod)i.Operand).GenericArguments[0].Name == "AnimatorOverrideController";
            Metodo(mres, "initResourceConfig").Body.Instructions.Single(inst).Operand = an("Mesmo"); Metodo(Tipo("Battle.ActorModel"), "Init").Body.Instructions.Single(inst).Operand = an("Mesmo");
            var no = Metodo(mres, "initResourceConfig").Body.Instructions.Single(i => i.OpCode == OpCodes.Newobj && ((MethodReference)i.Operand).DeclaringType.Name == "AnimatorOverrideController"); no.OpCode = OpCodes.Call; no.Operand = an("Novo");
            var od = Metodo(mres, "OnDestroy").Body.Instructions; od.First(i => i.OpCode == OpCodes.Call && ((MethodReference)i.Operand).Name == "Destroy" && i.Previous.Operand.ToString().Contains("get_overrideController")).Operand = an("Soltar");
            var tr = mres.Methods.Single(m => m.Name == "ReplaceAnimatorStateClip" && m.HasBody && m.Body.Instructions.Any(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "set_Item")).Body.Instructions;
            int f0 = tr.ToList().FindIndex(i => i.OpCode == OpCodes.Ret); var alvo = tr[f0 + 1]; var geto = (MethodReference)tr.First(i => i.OpCode == OpCodes.Call && ((MethodReference)i.Operand).Name == "get_overrideController").Operand; var seto = mres.Methods.Single(m => m.Name == "set_overrideController");
            var novos0 = new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Call, geto), Instruction.Create(OpCodes.Call, an("Proprio")), Instruction.Create(OpCodes.Call, seto) };
            for (int i = 0; i < novos0.Length; i++) tr.Insert(f0 + 1 + i, novos0[i]);
            foreach (var i in tr) if (i.Operand == alvo) i.Operand = novos0[0];
        }

        // 6p. Filme 2D opaco: para o mapa por baixo (VideoVita.Cobre).
        if (vita) {
            var ov = Metodo(Tipo("MoviePlayer2D"), "OnVideoFrameReady").Body.Instructions; var fm = (FieldReference)ov.First(i => i.OpCode == OpCodes.Ldfld && ((FieldReference)i.Operand).Name == "maskTexList").Operand;
            var cb = compat("Fantasian.Video.VideoVita", "Cobre"); int pos0 = 0; foreach (var i in new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, fm), Instruction.Create(OpCodes.Call, cb) }) ov.Insert(pos0++, i);
        }

        if (vita) Idiomas(res, compat);

        // 6o. Copia da tela para os efeitos de refracao, depois da profundidade combinada (Tela, em Fantasian.Efeitos.cs).
        if (vita) {
            foreach (var i in Metodo(Tipo("RenderManager"), "GetTempRenderTexture").Body.Instructions) if (i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "SupportsRenderTextureFormat") i.Operand = compat("Fantasian.Compat.Oculta", "Suporta");     // Enum.IsDefined por reflexao a cada passada
            // o pos-efeito ignora a imagem recebida: em vez de OnRenderImage (que obriga a engine a limpar, gravar e copiar uma tela so para isso), roda no OnPostRender e grava direto no quadro
            { var pel = Tipo("PostEffectLayer"); var ori = Metodo(pel, "OnRenderImage"); ori.Name = "FantasianPosEfeito"; { var r0 = ori.Body.Instructions.First(i => i.OpCode == OpCodes.Ret); var pz = ori.Body.GetILProcessor(); r0.OpCode = OpCodes.Ldarg_0; pz.InsertAfter(r0, Instruction.Create(OpCodes.Ret)); pz.InsertAfter(r0, Instruction.Create(OpCodes.Call, compat("Fantasian.Compat.Tela", "Vazia"))); } var opr = new MethodDefinition("OnPostRender", Mono.Cecil.MethodAttributes.Private | Mono.Cecil.MethodAttributes.HideBySig, mod.TypeSystem.Void); pel.Methods.Add(opr);
              var pl = opr.Body.GetILProcessor(); pl.Emit(OpCodes.Ldarg_0); pl.Emit(OpCodes.Ldnull); pl.Emit(OpCodes.Ldnull); pl.Emit(OpCodes.Call, ori); pl.Emit(OpCodes.Ret); }
            var rcb = Metodo(Tipo("FieldCameraSwitcher"), "RefreshCommandBuffer").Body.Instructions; Func<string, Instruction> prim = n => rcb.First(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == n);
            int ib = rcb.ToList().FindLastIndex(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "Blit"); var campoCb = (FieldReference)rcb.Last(i => i.OpCode == OpCodes.Ldfld && ((FieldReference)i.Operand).Name == "afterOpaqueCommandBuffer").Operand;
            var pecas = new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, campoCb), Instruction.Create(OpCodes.Call, (MethodReference)prim("get_Instance").Operand), Instruction.Create(OpCodes.Callvirt, (MethodReference)prim("get_colorRenderTexture").Operand), Instruction.Create(OpCodes.Call, compat("Fantasian.Compat.Tela", "Copiar")) };
            for (int i = 0; i < pecas.Length; i++) rcb.Insert(ib + 1 + i, pecas[i]);
        }

        // 6k. Ritmo dos quadros e varredura do cache de sons so quando ha som carregando.
        if (vita) {
            var ef = mod.ImportReference(new FieldReference("Pendente", mod.TypeSystem.Boolean, compat("Fantasian.Compat.Efeitos", "Pegar").DeclaringType));
            var sci = Tipo("SoundCacheItem"); var est = sci.Fields.Single(f => f.Name == "loadState");
            Func<Instruction[]> liga = () => new[] { Instruction.Create(OpCodes.Ldc_I4_1), Instruction.Create(OpCodes.Stsfld, ef) };
            var li = Metodo(sci, "LoadAsync").Body.Instructions; int f1 = li.ToList().FindIndex(i => i.OpCode == OpCodes.Stfld && ((FieldReference)i.Operand).Name == "loadState" && i.Previous.OpCode == OpCodes.Ldc_I4_1);
            if (f1 < 0) throw new Exception("LoadAsync sem estado 1"); foreach (var i in liga()) li.Insert(++f1, i);
            var ui = Metodo(sci, "Update").Body.Instructions; int f2 = ui.ToList().FindIndex(i => i.OpCode.Name.StartsWith("bne.un")); foreach (var i in liga()) ui.Insert(++f2, i);
            var su = Metodo(Tipo("SoundCache"), "Update").Body.Instructions; var s0 = su[0]; int f3 = 0;
            foreach (var i in new[] { Instruction.Create(OpCodes.Ldsfld, ef), Instruction.Create(OpCodes.Brtrue, s0), Instruction.Create(OpCodes.Ret) }) su.Insert(f3++, i);
            su.Insert(f3, Instruction.Create(OpCodes.Nop)); su[1].Operand = su[f3]; su.Insert(f3 + 1, Instruction.Create(OpCodes.Ldc_I4_0)); su.Insert(f3 + 2, Instruction.Create(OpCodes.Stsfld, ef));
            var fr = Metodo(Tipo("ScreenMonitor"), "SetFrameRate"); fr.Body.Instructions.Clear(); fr.Body.ExceptionHandlers.Clear();
            foreach (var i in new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldarg_1), Instruction.Create(OpCodes.Call, compat("Fantasian.Port.Ritmo", "Aplicar")), Instruction.Create(OpCodes.Ret) }) fr.Body.Instructions.Add(i);
            var ap = Metodo(Tipo("AppDelegate"), "RuntimeInitializeApplication").Body.Instructions; int f4 = ap.ToList().FindIndex(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == "set_targetFrameRate");
            ap.Insert(f4 + 1, Instruction.Create(OpCodes.Call, compat("Fantasian.Port.Ritmo", "Iniciar")));
        }

        // 6f. Medidor de memoria por carregamento (so fala se existir ux0:data/FANTASIAN/medir).
        if (vita) {
            var marcar = compat("Fantasian.Port.Registro", "Marcar");
            foreach (var par in new[] { new[] { "DatabaseManager", "LoadResourcesInternal" }, new[] { "LoaderHelper", "GetAsset" } })
                foreach (var m in Tipo(par[0]).Methods.Where(x => x.Name == par[1] && x.HasBody)) {
                    var ci = m.Body.Instructions; var ret = ci.Last(); if (ret.OpCode != OpCodes.Ret) throw new Exception(m.FullName);
                    var pi = m.Parameters.Single(q => q.ParameterType.FullName == "System.String");
                    ci.Insert(ci.Count - 1, Instruction.Create(OpCodes.Ldarg, pi)); ci.Insert(ci.Count - 1, Instruction.Create(OpCodes.Call, marcar));
                }
        }

        if (vita && Environment.GetEnvironmentVariable("DIAG") == "1") {
            var marcar = compat("Fantasian.Port.Registro", "Marcar");
            foreach (var t in mod.GetTypes().Where(t => !t.HasGenericParameters && t.BaseType != null && t.IsClass)) foreach (var m in t.Methods.Where(x => x.HasBody && !x.IsStatic && x.Parameters.Count == 0 && x.ReturnType.MetadataType == MetadataType.Void && (x.Name == "Awake" || x.Name == "Start" || x.Name == "OnEnable" || x.Name.StartsWith("Init")))) {
                var ils = m.Body.GetILProcessor(); var pr = m.Body.Instructions[0];
                ils.InsertBefore(pr, Instruction.Create(OpCodes.Ldstr, "~ antes de " + t.FullName + "." + m.Name)); ils.InsertBefore(pr, Instruction.Create(OpCodes.Call, marcar));
            }
        }
        if (vita) {     // marcos com coleta: onde a memoria fica de fato
            var marcar = compat("Fantasian.Port.Registro", "Marcar");
            Action<string, string, string, bool> marco = (tipo, metodo, chama, antes) => {
                foreach (var m in Tipo(tipo).Methods.Where(x => x.Name == metodo && x.HasBody)) {
                    var ci = m.Body.Instructions; var ils = m.Body.GetILProcessor();
                    if (chama == null) { var fim = ci.Last(); var s1 = Instruction.Create(OpCodes.Ldstr, "= fim de " + tipo + "." + metodo); ils.InsertBefore(fim, s1); ils.InsertBefore(fim, Instruction.Create(OpCodes.Call, marcar)); foreach (var j in ci.ToList()) if (j.Operand == fim) j.Operand = s1; foreach (var h in m.Body.ExceptionHandlers) if (h.HandlerEnd == fim) h.HandlerEnd = s1; return; }
                    foreach (var i in ci.Where(i => i.Operand is MethodReference && ((MethodReference)i.Operand).Name == chama).ToList()) {
                        var s0 = Instruction.Create(OpCodes.Ldstr, "= " + tipo + "." + metodo + " apos " + chama); ils.InsertAfter(i, s0); ils.InsertAfter(s0, Instruction.Create(OpCodes.Call, marcar));
                    }
                }
            };
            marco("SoundManager", "Awake", "AddRange", false); marco("SoundManager", "Awake", "set_soundTuneInfoTable", false); marco("SoundManager", "Awake", "LoadSounds", false);
            marco("DatabaseManager", "LoadDatabase", "SetLanguageType", false); marco("DatabaseManager", "LoadDatabase", null, false);
            marco("GameManager", "Init", "Initialize", false); marco("GameManager", "Init", "Clean", false);
        }

        // Os trechos inseridos podem afastar o destino de um desvio curto (+-127 bytes): todos viram longos.
        var longo = new Dictionary<Code, OpCode> { { Code.Br_S, OpCodes.Br }, { Code.Brtrue_S, OpCodes.Brtrue }, { Code.Brfalse_S, OpCodes.Brfalse }, { Code.Beq_S, OpCodes.Beq }, { Code.Bne_Un_S, OpCodes.Bne_Un }, { Code.Bge_S, OpCodes.Bge }, { Code.Bgt_S, OpCodes.Bgt }, { Code.Ble_S, OpCodes.Ble }, { Code.Blt_S, OpCodes.Blt }, { Code.Bge_Un_S, OpCodes.Bge_Un }, { Code.Bgt_Un_S, OpCodes.Bgt_Un }, { Code.Ble_Un_S, OpCodes.Ble_Un }, { Code.Blt_Un_S, OpCodes.Blt_Un }, { Code.Leave_S, OpCodes.Leave } };
        foreach (var m in mod.GetTypes().SelectMany(t => t.Methods).Where(m => m.HasBody)) foreach (var i in m.Body.Instructions) { OpCode l; if (longo.TryGetValue(i.OpCode.Code, out l)) i.OpCode = l; }

        // 7. Referencias.
        var controles = res.Resolve(new AssemblyNameReference("Fantasian.Controles", new Version(0, 0, 0, 0))).Name;
        var refc = new AssemblyNameReference(controles.Name, controles.Version); mod.AssemblyReferences.Add(refc);
        asm.Write(a[1]);   // grava e rele: so assim a tabela de TypeRef reflete o que sobrou
        asm = AssemblyDefinition.ReadAssembly(new MemoryStream(File.ReadAllBytes(a[1])), new ReaderParameters { AssemblyResolver = res }); mod = asm.MainModule;
        refc = mod.AssemblyReferences.Single(x => x.Name == controles.Name);
        foreach (var t in mod.GetTypeReferences().Where(t => t.DeclaringType == null && t.Scope.Name == "Rewired_Core")) { log.Add("Rewired -> Controles: " + t.FullName); t.Scope = refc; }
        var vistos = new Dictionary<string, AssemblyNameReference>();
        foreach (var x in mod.AssemblyReferences.ToList()) {
            AssemblyNameReference antes;
            if (vistos.TryGetValue(x.Name, out antes)) { foreach (var t in mod.GetTypeReferences().Where(t => t.Scope == x)) t.Scope = antes; mod.AssemblyReferences.Remove(x); log.Add("referencia duplicada unida: " + x.Name); continue; }
            vistos[x.Name] = x;
            if (x.Name.StartsWith("Rewired_") || x.Name.StartsWith("com.rlabrecque") || x.Name == "System.IO.Compression" || x.Name == "System.Data") {
                var uso = mod.GetTypeReferences().Where(t => t.Scope == x).Select(t => t.FullName).ToList();
                if (uso.Count > 0) throw new Exception(x.Name + " ainda em uso: " + string.Join(", ", uso));
                mod.AssemblyReferences.Remove(x); log.Add("referencia removida: " + x.Name);
            }
        }
        asm.Write(a[1]);
        var mr = AssemblyDefinition.ReadAssembly(a[1]).MainModule;
        log.Add("P/Invokes restantes: " + string.Join(", ", mr.GetTypes().SelectMany(t => t.Methods).Where(m => m.IsPInvokeImpl).GroupBy(m => m.PInvokeInfo.Module.Name).Select(g => g.Key + "=" + g.Count())));
        File.WriteAllLines(a[3], log); Console.WriteLine(a[2] + ": " + log.Count + " registros; " + log.Last());
        return 0;
    }
}
