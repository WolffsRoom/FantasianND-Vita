// Vozes e volumes compactos: as duas tabelas ocupavam ~29 MB de heap gerenciado; aqui sao ~0,7 MB (sons.py).
using System;
using System.IO;
using System.Text;
using UnityEngine;

namespace Fantasian.Compat {
    public static class Sons {
        static byte[] nomes, pasta; static int[] inicio; static ushort[] volume; static float[] valores; static string[] pastas;
        static void Abrir() {
            var b = File.ReadAllBytes(Application.streamingAssetsPath + "/sons.bin");
            int n = BitConverter.ToInt32(b, 4), nt = BitConverter.ToInt32(b, 8), nd = BitConverter.ToInt32(b, 12), nb = BitConverter.ToInt32(b, 16), p = 20;
            inicio = new int[n + 1]; Buffer.BlockCopy(b, p, inicio, 0, 4 * (n + 1)); p += 4 * (n + 1);
            volume = new ushort[n]; Buffer.BlockCopy(b, p, volume, 0, 2 * n); p += 2 * n;
            pasta = new byte[n]; Buffer.BlockCopy(b, p, pasta, 0, n); p += n;
            valores = new float[nt * 3]; Buffer.BlockCopy(b, p, valores, 0, 12 * nt); p += 12 * nt;
            pastas = Encoding.UTF8.GetString(b, p, nd).Split('\n'); p += nd;
            nomes = new byte[nb]; Buffer.BlockCopy(b, p, nomes, 0, nb);
        }
        static int Achar(string id) {
            if (string.IsNullOrEmpty(id)) return -1;
            if (nomes == null) Abrir();
            return Pacotes.Procurar(nomes, inicio, id);
        }
        /// Caminho da voz, ou null se o id nao for de voz.
        public static string Voz(string id) { int i = Achar(id); return i < 0 || pasta[i] == 0 ? null : pastas[pasta[i] - 1] + "/" + id; }
        /// Posicao dos tres valores (volume, pitchMin, pitchMax) em Valor(), ou -1.
        public static int Volume(string id) { int i = Achar(id); return i < 0 || volume[i] == 0 ? -1 : (volume[i] - 1) * 3; }
        public static float Valor(int i) { return valores[i]; }
    }
}
