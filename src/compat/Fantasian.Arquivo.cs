// Dados do jogo em poucos arquivos grandes. Um VPK com milhares de bundles soltos leva muito tempo para instalar;
// aqui todos ficam em dados0.pak, dados1.pak... e a Unity abre cada um pelo deslocamento (AssetBundle.LoadFromFile(arquivo, 0, offset)).
// dados.idx segue a ordem de pacotes.bin: para cada bundle, setor de 2 KB (uint) e numero do .pak (byte; 255 = nao incluido).
// Procura em ux0:data/FANTASIAN/ e depois no pacote. Um bundle solto na arvore original continua valendo quando nao esta no indice.
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Fantasian.Compat {
    public static class Arquivo {
        const string Raiz = "/StandaloneWindows64/packA/";
        static string pasta; static uint[] setor; static byte[] pak; static string[] nomes; static bool aberto;
        public static string Fora { get { return "ux0:data/FANTASIAN/"; } }
        static void Abrir() {
            aberto = true;
            foreach (var p in new[] { Fora, Application.streamingAssetsPath + "/" }) {
                if (!File.Exists(p + "dados.idx")) continue;
                var b = File.ReadAllBytes(p + "dados.idx"); int n = BitConverter.ToInt32(b, 4), q = BitConverter.ToInt32(b, 8);
                setor = new uint[n]; Buffer.BlockCopy(b, 12, setor, 0, 4 * n); pak = new byte[n]; Buffer.BlockCopy(b, 12 + 4 * n, pak, 0, n);
                nomes = new string[q]; for (int i = 0; i < q; i++) nomes[i] = p + "dados" + i + ".pak";
                foreach (var a in nomes) if (FantasianPrenderArquivo(a) == 0) Debug.LogError("[dados] nao prendeu " + a);
                pasta = p; break;
            }
            Debug.Log("[dados] " + (pasta == null ? "bundles soltos" : pasta + ", " + nomes.Length + " arquivo(s)"));
        }
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern int FantasianPrenderArquivo(string caminho);
        static bool Achar(string caminho, out string arquivo, out ulong desloca) {
            Novos++; parado = Time.realtimeSinceStartup; arquivo = caminho; desloca = 0; if (!aberto) Abrir(); if (pasta == null) return false;
            int k = caminho.IndexOf(Raiz, StringComparison.Ordinal); if (k < 0) return false;
            if (Idiomas.Substituto(caminho.Substring(k + Raiz.Length), out arquivo, out desloca)) return true; arquivo = caminho; desloca = 0;     // fontes com cirilico e imagens do idioma
            int i = Pacotes.Indice(caminho.Substring(k + Raiz.Length)); if (i < 0 || i >= pak.Length || pak[i] == 255) return false;
            arquivo = nomes[pak[i]]; desloca = (ulong)setor[i] << 11; return true;
        }
        public static bool Existe(string nome) { if (!aberto) Abrir(); if (pasta == null) return false; int i = Pacotes.Indice(nome); return i >= 0 && i < pak.Length && pak[i] != 255; }
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern int FantasianFecharArquivos();
        public static int Novos; static float parado; static int quietos;
        /// Bundles ainda abrindo: a engine le o cabecalho numa thread de fundo ANTES de por o pedido na fila que o nativo consulta.
        static readonly List<AssetBundleCreateRequest> abrindo = new List<AssetBundleCreateRequest>();
        /// Chamado todo quadro: fecha os arquivos dos bundles abertos (ate 27 KB cada) quando nada esta carregando ha alguns quadros.
        public static void Aliviar() {
            for (int i = abrindo.Count - 1; i >= 0; i--) if (abrindo[i].isDone) { abrindo[i] = abrindo[abrindo.Count - 1]; abrindo.RemoveAt(abrindo.Count - 1); }
            if (abrindo.Count > 0) { quietos = 0; return; }
            if (Novos == 0 || ++quietos < 4) return; float t = Time.realtimeSinceStartup;
            if (Novos < 48 && t - parado < 1f) return;
            int r = FantasianFecharArquivos(); if (r == 0) { quietos = 0; return; } if (Fantasian.Port.Registro.Medindo) Fantasian.Port.Registro.Linha("[dados] fechou os arquivos de " + Novos + " bundles (" + r + "), livre " + Fantasian.Port.Registro.Livre()); Novos = 0; parado = t;
        }
        public static AssetBundle Carregar(string caminho) {
            string a; ulong d; var r = Achar(caminho, out a, out d) ? AssetBundle.LoadFromFile(a, 0, d) : AssetBundle.LoadFromFile(caminho);
            if (r == null) Debug.LogError("[dados] nao abriu: " + caminho); return r;
        }
        public static AssetBundleCreateRequest CarregarAsync(string caminho) { string a; ulong d; var r = Achar(caminho, out a, out d) ? AssetBundle.LoadFromFileAsync(a, 0, d) : AssetBundle.LoadFromFileAsync(caminho); if (r != null) abrindo.Add(r); return r; }
    }
}
