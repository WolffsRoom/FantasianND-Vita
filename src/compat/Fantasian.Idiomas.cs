// Idiomas das traducoes de fas como opcoes do proprio jogo. O enum LanguageType ja previa it, de, es_ES e pt_BR, e a cena de titulo traz uma janela
// "MultiLanguage" com lista suspensa que a versao final nao usava: aqui ela passa a valer. O russo entra como LanguageType 12.
// Conteudo em ux0:data/FANTASIAN/idiomas/ (feito por /tools/idiomas): chaves.bin, vozes.bin, <idioma>.bin, idiomas.idx e idiomas.pak
// (fontes com cirilico, para todos, e imagens com texto, por idioma). Sem a pasta, o jogo fica como antes: japones e ingles.
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.UI;

namespace Fantasian.Compat {
    public static class Idiomas {
        const string Pasta = "ux0:data/FANTASIAN/idiomas/", Marca = "=idioma/";
        static readonly int[] tipos = { 0, 1, 4, 6, 7, 3, 12 };                                   // LanguageType, na ordem do menu
        static readonly string[] nomes = { "日本語", "English", "Deutsch", "Español", "Português (BR)", "Italiano", "Русский" };
        static readonly string[] arquivos = { null, null, "de", "es", "pt", "it", "ru" };
        static List<int> lista; static int atual = -1;

        static List<int> Lista() {
            if (lista != null) return lista; lista = new List<int>(); bool base_ = File.Exists(Pasta + "chaves.bin") && File.Exists(Pasta + "vozes.bin");
            for (int i = 0; i < tipos.Length; i++) if (arquivos[i] == null || base_ && File.Exists(Pasta + arquivos[i] + ".bin")) lista.Add(i);
            Debug.Log("[idiomas] " + lista.Count + " opcoes"); return lista;
        }
        static int Pos(int tipo) { var l = Lista(); for (int i = 0; i < l.Count; i++) if (tipos[l[i]] == tipo) return i; return 1; }      // desconhecido ou sem arquivo: ingles
        static string Arquivo_(int tipo) { return arquivos[Lista()[Pos(tipo)]]; }

        // --- menu
        /// Ha traducoes instaladas? (get_windowController escolhe a janela com lista)
        public static bool Tem() { return Lista().Count > 2; }
        public static int DeIndice(int i) { var l = Lista(); return tipos[l[i < 0 || i >= l.Count ? 1 : i]]; }
        public static int ParaIndice(int tipo) { return Pos(tipo); }
        /// No lugar de BaseDropdown.Init: nomes nativos, sem passar pelo catalogo.
        public static void Preparar(Dropdown d) {
            var o = new List<Dropdown.OptionData>(); foreach (int i in Lista()) o.Add(new Dropdown.OptionData(nomes[i])); d.options = o;
        }

        /// Texto dos controles deslizantes de passo inteiro (volume, brilho).
        public static long Inteiro(float v) { return (long)(v < 0f ? v - 0.5f : v + 0.5f); }

        // --- idioma em uso
        static string Ultimo { get { return Pasta + "ultimo"; } }
        static int DoConsole() {
            int t; switch (Application.systemLanguage) {
                case SystemLanguage.Japanese: return 0; case SystemLanguage.German: t = 4; break; case SystemLanguage.Spanish: t = 6; break;
                case SystemLanguage.Portuguese: t = 7; break; case SystemLanguage.Italian: t = 3; break; case SystemLanguage.Russian: t = 12; break; default: return 1; }
            return tipos[Lista()[Pos(t)]];
        }
        /// Valor padrao de SystemDataContainer.GetLanguageType (so vale enquanto nada foi escolhido).
        public static int Padrao() { return DoConsole(); }
        /// Catalogo aberto em LoadDatabase, antes das opcoes salvas: o ultimo usado, para nao carregar dois.
        public static int Inicial() {
            try { if (File.Exists(Ultimo)) return tipos[Lista()[Pos(int.Parse(File.ReadAllText(Ultimo)))]]; } catch (Exception) { }
            return DoConsole();
        }
        /// Fontes, velocidade do texto etc. tratam as traducoes como ingles.
        public static int Base(int tipo) { return tipo == 0 ? 0 : 1; }
        static void Usar(int tipo) {
            if (atual == tipo) return; atual = tipo; ativo = Arquivo_(tipo);
            try { if (Directory.Exists(Pasta)) File.WriteAllText(Ultimo, tipo.ToString()); } catch (Exception) { }
        }

        // --- catalogo de mensagens
        /// MessageCatalogSelector.GetMessageCatalogPath
        public static string Catalogo(int tipo) {
            Usar(tipo); return ativo != null ? Marca + ativo : tipo == 0 ? "MessageCatalog/Message_ja" : "MessageCatalog/Message_en_US";
        }
        public static bool Extra(string caminho) { return caminho.StartsWith(Marca, StringComparison.Ordinal); }
        /// Tres listas paralelas: chaves, mensagens e vozes (o laco que monta o MessageCatalog fica no jogo, feito pelo PatchPlataforma).
        public static string[][] Ler(string caminho) {
            float t = Time.realtimeSinceStartup; string q = caminho.Substring(Marca.Length);
            var r = new[] { Tabela("chaves"), Tabela(q), Tabela("vozes") }; if (r[0].Length != r[1].Length || r[0].Length != r[2].Length) throw new Exception("idiomas/" + q + ".bin nao combina com chaves.bin");
            Debug.Log("[idiomas] " + q + ": " + r[0].Length + " textos em " + ((Time.realtimeSinceStartup - t) * 1000f).ToString("0") + " ms"); return r;
        }
        /// "FNDT", n, u, n indices (ushort), u+1 deslocamentos (int), UTF-8. Textos repetidos sao um objeto so.
        static string[] Tabela(string nome) {
            var b = File.ReadAllBytes(Pasta + nome + ".bin"); if (b.Length < 12 || b[0] != 'F' || b[3] != 'T') throw new Exception("idiomas/" + nome + ".bin invalido");
            int n = BitConverter.ToInt32(b, 4), u = BitConverter.ToInt32(b, 8), p = 12 + 2 * n, z = p + 4 * (u + 1); var s = new string[u]; var r = new string[n];
            for (int i = 0; i < u; i++) { int a = BitConverter.ToInt32(b, p + 4 * i); s[i] = Encoding.UTF8.GetString(b, z + a, BitConverter.ToInt32(b, p + 4 * i + 4) - a); }
            for (int i = 0; i < n; i++) r[i] = s[b[12 + 2 * i] | b[13 + 2 * i] << 8]; return r;
        }

        // --- bundles trocados (fontes para todos; imagens com texto por idioma)
        static Dictionary<string, uint> geral, doIdioma; static string ativo, lido; static bool aberto;
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern int FantasianPrenderArquivo(string caminho);
        /// "FNDL", n, e por entrada: 2 letras do idioma ("--" = todos), setor de 2 KB (uint), tamanho do nome (byte) e o nome (ASCII, sem packA/).
        static void Abrir() {
            aberto = true; lido = ativo; geral = new Dictionary<string, uint>(StringComparer.Ordinal); doIdioma = new Dictionary<string, uint>(StringComparer.Ordinal);
            if (!File.Exists(Pasta + "idiomas.idx") || !File.Exists(Pasta + "idiomas.pak")) return;
            var b = File.ReadAllBytes(Pasta + "idiomas.idx"); int n = BitConverter.ToInt32(b, 4), p = 8;
            for (; n > 0; n--) {
                string l = Encoding.ASCII.GetString(b, p, 2), k = Encoding.ASCII.GetString(b, p + 7, b[p + 6]); uint s = BitConverter.ToUInt32(b, p + 2); p += 7 + b[p + 6];
                if (l == "--") geral[k] = s; else if (l == ativo) doIdioma[k] = s;
            }
        }
        static bool preso;
        /// Chamado por Arquivo.Achar antes do indice geral. nome: caminho depois de packA/.
        public static bool Substituto(string nome, out string arquivo, out ulong desloca) {
            arquivo = null; desloca = 0; if (!aberto || lido != ativo) Abrir(); uint s;
            if (!doIdioma.TryGetValue(nome, out s) && !geral.TryGetValue(nome, out s)) return false;
            arquivo = Pasta + "idiomas.pak"; desloca = (ulong)s << 11;
            if (!preso) { preso = true; if (FantasianPrenderArquivo(arquivo) == 0) Debug.LogError("[idiomas] nao prendeu " + arquivo); } return true;
        }
    }
}
