// Modelos dos personagens jogaveis. No original os 8 (malhas, texturas e todas as animacoes, ~67 MB) ficam carregados desde o titulo.
// Aqui so ficam prontos os 3 ativos do grupo, e so em mapa com encontros; nas cidades, nenhum. Batalha, campo e cenas ja tem
// carregadores proprios (PlayerLoader, FieldCharacter, GameObjectTrackResource), que pedem o que falta; e CreateModelResource
// carrega na hora se alguem usar um modelo ausente (PatchPlataforma, 6q).
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Fantasian.Teste {
    public sealed class Elenco : MonoBehaviour {
        const uint Folga = 45;      // MB livres para adiantar o proximo modelo
        static readonly HashSet<string> comEncontro = new HashSet<string>("bluecave_01 bluecave_02 chaoscave_01 chaoscave_02 chaoscave_03 chaosworld_01 chaosworld_02 chaosworld_03 chaosworld_04 cityvibra_subway01 cityvibra_subway02 eastbence_01 factory_deep01 factory_deep02 factory_deep03 factory_in01 factory_in02 factory_in03 factory_out01 forestkina_01 forestkina_02 forestkina_03 forestkina_04 forestkina_05 golemhill_01 golemhill_02 golemhill_03 golemhill_04 guild_01 guild_02 hiddenvalley_01 hiddenvalley_02 hiddenvalley_03 hiddenvalley_04 lasttemple_02 lasttemple_03 lasttemple_04 lasttemple_05 lasttemple_06 lasttemple_07 lasttemple_09 lasttemple_52 machinecity_01 machinecity_highway machinecity_scrapyard1 machinecity_scrapyard2 machinecity_wormholeroute01 machinecity_wormholeroute02 machinecity_wormholeroute52 maze_01 maze_02 maze_03 maze_04 maze_05 maze_06 mtvibra_01 mtvibra_02 mtvibra_03 networkarea_01 oldtownen_01 portbence_21 secretpath_cave01 secretpath_cave02 secretpath_snow01 secretpath_snow02 shangrila_01 shangrila_02 shangrila_03 shikaisinsyoku_01 shikaisinsyoku_02 shikaisinsyoku_03 shipuzura_deck51 shipuzura_deep01 shipuzura_deep21 shipuzura_deep31 shipuzura_deep32 shipuzura_deep51 shipuzura_deep52 shipuzura_engine01 shipuzura_engine21 shipuzura_engine31 shipuzura_engine51 shipuzura_hall01 shipuzura_hall51 shipuzura_out01 shipuzura_out02 shipuzura_out51 shipuzura_out52 slamvibra_subway01 slamvibra_subway02 slamvibra_subway03 slamvibra_subway04_1 snowfield_01 snowfield_02 snowfield_03 snowfield_04 test01_01 thetoybox_route01 thetoybox_route02 thetoybox_route03 townenroad_01 toyboxmidi_route01 toyboxmidi_route02 wonderisland_01 wonderisland_02 wonderisland_03 wonderisland_13 worldmap_01 wormhole_01 wormhole_02".Split(' '));
        readonly Dictionary<string, ResourceHandle> prontos = new Dictionary<string, ResourceHandle>(); float proximo;
        void Awake() { Fantasian.Compat.Elenco.Mudanca = Mudar; }
        void Mudar(string id, string sub) { if (!comEncontro.Contains((id + "_" + sub).ToLowerInvariant())) Soltar(null); }
        void Soltar(HashSet<string> menos) {
            foreach (var k in prontos.Keys.ToArray()) if (menos == null || !menos.Contains(k)) { ResourceManager.Instance.UnloadModel(prontos[k]); prontos.Remove(k); }
        }
        void Update() {
            float t = Time.unscaledTime; if (t < proximo) return; proximo = t + 0.5f;
            if (!FieldManager.EnableInstance || !GameManager.EnableInstance) { if (prontos.Count > 0 && !FieldManager.EnableInstance) Soltar(null); return; }
            var f = FieldManager.Instance; if (f.mode != FieldManager.Mode.FreeWalk || f.CurrentMapInfo == null || !ResourceManager.Instance.IsLoaded) return;
            var m = f.CurrentMapInfo; if (!comEncontro.Contains((m.id + "_" + m.subId).ToLowerInvariant())) { Soltar(null); return; }
            var p = GameManager.Instance.PlayerParty; if (p == null || p.Units == null) return;
            var quero = new HashSet<string>(p.Units.Where(u => u != null && u.active).OrderBy(u => u.order).Take(PlayerParty.ActiveUnitNum).Select(u => u.characterId)); Soltar(quero);
            foreach (var k in quero) {
                if (prontos.ContainsKey(k)) continue; if (Fantasian.Port.Registro.Livre() < Folga) return;
                var h = ResourceManager.CreateHandle(ResourceInitMode.Field, DatabaseManager.Instance.characterTable.Find(k)); prontos[k] = h; ResourceManager.Instance.LoadModelAsync(h); proximo = t + 1.5f; return;   // um por vez
            }
        }
    }
}
