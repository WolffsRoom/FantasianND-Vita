// Os 1.515 roteiros Lua ficam num arquivo so (roteiros.py). O jogo abre um AssetBundle por roteiro e mantem todos
// abertos, a ~34 KB cada; aqui o carregamento e so contagem de referencia, e o texto e lido quando o jogo o pede.
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;

namespace Fantasian.Compat {
    /// Funcoes a mais do Lua do port (native/fantasian_slua.c).
    public static class LuaVita {
        /// Empilha a funcao que embrulha o metodo do C#; uma por metodo, comum a todos os roteiros.
        [System.Runtime.InteropServices.DllImport("__Internal", CallingConvention = System.Runtime.InteropServices.CallingConvention.Cdecl)] public static extern void FantasianFuncaoCS(IntPtr L, IntPtr funcao, int embrulho);
        /// 0 antes do registro dos tipos (devolve 1 se o estado ja recebeu tudo do molde), 1 depois.
        [System.Runtime.InteropServices.DllImport("__Internal", CallingConvention = System.Runtime.InteropServices.CallingConvention.Cdecl)] public static extern int FantasianMolde(IntPtr L, int gravar);
    }
    public static class Roteiros {
        static FileStream arq; static byte[] chaves, nomes; static int[] ic, ino, idd;
        static readonly Dictionary<string, WeakReference> vivos = new Dictionary<string, WeakReference>();
        public static bool Virtual(string bundle) { return bundle.StartsWith("txt/", StringComparison.Ordinal); }
        static void Abrir() {
            arq = new FileStream(Application.streamingAssetsPath + "/roteiros.bin", FileMode.Open, FileAccess.Read, FileShare.Read, 4096);
            var c = Bytes(0, 16); int n = BitConverter.ToInt32(c, 4), nc = BitConverter.ToInt32(c, 8), nn = BitConverter.ToInt32(c, 12);
            var t = Bytes(16, 12 * (n + 1)); ic = new int[n + 1]; ino = new int[n + 1]; idd = new int[n + 1]; int b = 4 * (n + 1);
            Buffer.BlockCopy(t, 0, ic, 0, b); Buffer.BlockCopy(t, b, ino, 0, b); Buffer.BlockCopy(t, 2 * b, idd, 0, b);
            chaves = Bytes(16 + 3 * b, nc); nomes = Bytes(16 + 3 * b + nc, nn);
        }
        static byte[] Bytes(long onde, int quantos) {
            var r = new byte[quantos]; arq.Position = onde;
            for (int i = 0; i < quantos;) { int k = arq.Read(r, i, quantos - i); if (k <= 0) throw new EndOfStreamException("roteiros.bin"); i += k; }
            return r;
        }
        public static UnityEngine.Object Ler(string bundle) {
            WeakReference w; if (vivos.TryGetValue(bundle, out w)) { var a = w.Target as TextAsset; if (a != null) return a; }
            if (chaves == null) Abrir();
            int i = Pacotes.Procurar(chaves, ic, bundle); if (i < 0) { Debug.LogError("roteiro ausente: " + bundle); return null; }
            var t = new TextAsset(Encoding.UTF8.GetString(Bytes(idd[i], idd[i + 1] - idd[i]))) { name = Encoding.UTF8.GetString(nomes, ino[i], ino[i + 1] - ino[i]) };
            vivos[bundle] = new WeakReference(t); return t;
        }
    }
}
