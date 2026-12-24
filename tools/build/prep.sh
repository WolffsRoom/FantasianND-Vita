set -e
cd ~/w/cpp; rm -rf Managed strip; mkdir Managed
P=~/w/u18v/PlaybackEngines/PSP2Player; D=~/w/dll; ML=~/w/u18/MonoBleedingEdge/lib/mono/unityjit
cp $P/Variations/il2cpp/Managed/*.dll Managed/
cp ~/w/u18/UnityExtensions/Unity/GUISystem/Standalone/UnityEngine.UI.dll $D/fin/psp2/Fantasian.Game.dll $D/ctl/psp2/Fantasian.Controles.dll $D/out/{BytesHelper,DOTween,Fantasian.Firstpass,Fantasian.UnityCompat,Fantasian.Teste}.dll $D/u18/Unity.TextMeshPro.dll Managed/
# bibliotecas de classe referenciadas
python3 - <<'P'
import subprocess,os,re
M='/root/w/cpp/Managed/';L='/root/w/u18/MonoBleedingEdge/lib/mono/unityjit/'
todo=os.listdir(M);v=set(todo)
import shutil
while todo:
    f=todo.pop();t=subprocess.run(['monodis','--assemblyref',M+f],capture_output=True,text=True).stdout
    for n in re.findall(r'Name=(\S+)',t):
        d=n+'.dll'
        if d in v: continue
        v.add(d)
        if os.path.exists(L+d): shutil.copy(L+d,M+d);todo.append(d)
        else: print('falta',n,'de',f)
P
mono ~/w/dll/PatchMotor.exe Managed; mv Managed/Fantasian.Firstpass.novo Managed/Fantasian.Firstpass.dll; mv Managed/UnityEngine.UI.novo Managed/UnityEngine.UI.dll; mv -f Managed/mscorlib.novo Managed/mscorlib.dll
cp $P/Tools/native_link.xml platform_native_link.xml
echo '<linker><assembly fullname="UnityEngine" preserve="nothing"/></linker>' > modules.xml
A="Fantasian.Game Fantasian.Firstpass Fantasian.Controles Fantasian.UnityCompat Fantasian.Teste DOTween BytesHelper Unity.TextMeshPro UnityEngine.UI"
{ echo '<linker>'; for a in $A; do echo "<assembly fullname=\"$a\" preserve=\"all\"/>"; done; echo '</linker>'; } > types.xml
X=""; for x in $P/Whitelists/*.xml; do X="$X -x $x"; done
R=""; for a in $A; do R="$R -a Managed/$a.dll"; done
mono ~/w/u18v/il2cpp/build/UnityLinker.exe -out=strip -x=$P/Whitelists/Core.xml -x platform_native_link.xml -x modules.xml -x types.xml $X -d Managed $R --dotnetruntime=il2cpp --dotnetprofile=unityjit --use-editor-options
ls -la strip | head -80
