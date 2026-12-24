// Indice de bundles compacto. No jogo ele e um ScriptableObject com 35.774 nomes e 131.342 dependencias em string
// (~25 MB de heap gerenciado); aqui sao 1,7 MB em vetores, lidos de StreamingAssets/pacotes.bin (tools: pacotes.py).
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;

namespace Fantasian.Compat {
    public static class Pacotes {
        static byte[] nomes; static int[] inicio; static ushort[] lista; static int[] inicioLista; static ushort[] deps; static string[] texto;

        static void Abrir() {
            var b = File.ReadAllBytes(Application.streamingAssetsPath + "/pacotes.bin");
            int n = BitConverter.ToInt32(b, 4), nl = BitConverter.ToInt32(b, 8), nd = BitConverter.ToInt32(b, 12), nb = BitConverter.ToInt32(b, 16), p = 20;
            inicio = new int[n + 1]; Buffer.BlockCopy(b, p, inicio, 0, 4 * (n + 1)); p += 4 * (n + 1);
            inicioLista = new int[nl + 1]; Buffer.BlockCopy(b, p, inicioLista, 0, 4 * (nl + 1)); p += 4 * (nl + 1);
            lista = new ushort[n]; Buffer.BlockCopy(b, p, lista, 0, 2 * n); p += 2 * n;
            deps = new ushort[nd]; Buffer.BlockCopy(b, p, deps, 0, 2 * nd); p += 2 * nd;
            nomes = new byte[nb]; Buffer.BlockCopy(b, p, nomes, 0, nb);
            texto = new string[n];
        }
        public static IEnumerable<string> Todos() { if (nomes == null) Abrir(); for (int i = 0; i + 1 < inicio.Length; i++) yield return Encoding.UTF8.GetString(nomes, inicio[i], inicio[i + 1] - inicio[i]); }
        /// Posicao do bundle no indice, ou -1. Os nomes estao ordenados byte a byte (UTF-8).
        public static int Indice(string nome) {
            if (nomes == null) Abrir();
            return Procurar(nomes, inicio, nome);
        }
        internal static int Procurar(byte[] nomes, int[] inicio, string nome) {
            var q = Encoding.UTF8.GetBytes(nome); int a = 0, z = inicio.Length - 2;
            while (a <= z) {
                int m = (a + z) >> 1, i = inicio[m], f = inicio[m + 1], k = 0, c = 0;
                while (c == 0) {
                    if (i + k == f) { c = k == q.Length ? 0 : -1; if (c == 0) return m; }
                    else if (k == q.Length) c = 1;
                    else { c = nomes[i + k] - q[k]; k++; }
                }
                if (c < 0) a = m + 1; else z = m - 1;
            }
            return -1;
        }
        static string Nome(int i) { return texto[i] ?? (texto[i] = Encoding.UTF8.GetString(nomes, inicio[i], inicio[i + 1] - inicio[i])); }
        public static List<string> Dependencias(int i) {
            int l = lista[i], a = inicioLista[l], z = inicioLista[l + 1]; var r = new List<string>(z - a);
            for (; a < z; a++) r.Add(Nome(deps[a]));
            return r;
        }
    }
}
