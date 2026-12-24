# Compat + controles + segunda passada + auditoria
cd ~/w/dll
C="mcs -nologo -nostdlib -noconfig -target:library -nowarn:0618,0612,0436"
$C -unsafe -out:out/Fantasian.UnityCompat.dll $(for f in u18/*.dll; do case $f in u18/Unity.TextMeshPro.dll) ;; *) echo -r:$f;; esac; done) Fantasian.UnityCompat.cs Fantasian.Port.cs Fantasian.Perfil.cs Fantasian.Pacotes.cs Fantasian.Idiomas.cs Fantasian.Sons.cs Fantasian.Roteiros.cs Fantasian.Efeitos.cs Fantasian.Arquivo.cs || exit 1
cp out/Fantasian.UnityCompat.dll third/
for v in pc psp2; do D=""; [ $v = psp2 ] && D=-d:FANTASIAN_VITA
 $C $D -out:ctl/$v/Fantasian.Controles.dll -r:u18/mscorlib.dll -r:u18/System.Core.dll -r:u18/UnityEngine.CoreModule.dll -r:u18/UnityEngine.InputModule.dll -r:u18/UnityEngine.PSVitaModule.dll Fantasian.Controles.cs || exit 1
 mono PatchPlataforma.exe out/Fantasian.Game.dll fin/$v/Fantasian.Game.dll $v fin/$v.txt ctl/$v out u18 || exit 1
 mono audit.exe fin/$v/Fantasian.Game.dll ctl/$v out u18 | head; mono iface.exe fin/$v/Fantasian.Game.dll ctl/$v out u18 | tail -2
 monodis --assemblyref fin/$v/Fantasian.Game.dll | grep Name= | sort | uniq -d
done

$C -out:out/Fantasian.Teste.dll $(for f in u18/*.dll; do case $f in u18/Unity.TextMeshPro.dll) ;; *) echo -r:$f;; esac; done) -r:fin/psp2/Fantasian.Game.dll -r:out/Fantasian.UnityCompat.dll -r:ctl/psp2/Fantasian.Controles.dll Fantasian.Teste.cs Fantasian.Elenco.cs || exit 1
[ -n "$INSTR" ] && { mcs -nologo -r:Mono.Cecil.dll Instrumenta.cs -out:Instrumenta.exe && mono Instrumenta.exe fin/psp2/Fantasian.Game.dll /tmp/instr.dll ctl/psp2:out:u18 out/Fantasian.UnityCompat.dll && cp /tmp/instr.dll fin/psp2/Fantasian.Game.dll || exit 1; }
true
