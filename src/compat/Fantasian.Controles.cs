// Entrada do port, com a parte da API do Rewired que o jogo chama (plugin.gameutility.RewiredGameControllerModule):
// botoes e eixos por nome, um jogador, evento de conexao. Escrito do zero; nao contem codigo do Rewired.
// Compilado duas vezes: com FANTASIAN_VITA para o console, sem ele para o Editor/PC.
using System;
using System.Collections.Generic;
using UnityEngine;
#if FANTASIAN_VITA
using UnityEngine.PSVita;
#endif

namespace Rewired {
    public enum ControllerType { Keyboard = 0, Mouse = 1, Joystick = 2, Custom = 20 }

    public sealed class ControllerStatusChangedEventArgs : EventArgs {
        readonly string nome;
        internal ControllerStatusChangedEventArgs(string n) { nome = n; }
        public string name { get { return nome; } }
        public ControllerType controllerType { get { return ControllerType.Joystick; } }
    }

    public sealed class Player {
        internal Player() { }
        public bool GetButton(string nome) { return Controles.Botao(nome); }
        public float GetAxis(string nome) { return Controles.Eixo(nome); }
        public void SetVibration(int motor, float nivel, float duracao) { }   // o Vita nao vibra
    }

    public static class ReInput {
        public sealed class PlayerHelper {
            readonly Player jogador = new Player();
            internal PlayerHelper() { }
            public Player GetPlayer(int id) { return id == 0 ? jogador : null; }
        }

        static readonly PlayerHelper jogadores = new PlayerHelper();
        static bool conectado;
        public static event Action<ControllerStatusChangedEventArgs> ControllerConnectedEvent;
        public static event Action<ControllerStatusChangedEventArgs> ControllerDisconnectedEvent;

        public static PlayerHelper players { get { return jogadores; } }

        // O jogo consulta isto uma vez por quadro, antes de ler os botoes.
        public static bool isReady {
            get {
                string nome = Controles.Atualizar();
                bool agora = nome != null;
                if (agora != conectado) {
                    conectado = agora;
                    var evento = agora ? ControllerConnectedEvent : ControllerDisconnectedEvent;
                    if (evento != null) evento(new ControllerStatusChangedEventArgs(nome ?? ""));
                }
                return conectado;
            }
        }
    }

    /// Botoes apertados pelo roteiro de testes (Fantasian.Teste.cs), na ordem de Controles.bits.
    public static class Injetor { public static uint Botoes; public static Vector2 Eixo; }

    static class Controles {
        // Rampa radial: abaixo de Zona o analogico vale 0, em 1 - Borda ja vale 1.
        const float Zona = 0.18f, Borda = 0.05f;
        static readonly Dictionary<string, int> bits = new Dictionary<string, int>(StringComparer.Ordinal) {
            { "A", 0 }, { "B", 1 }, { "X", 2 }, { "Y", 3 }, { "Up", 4 }, { "Down", 5 }, { "Left", 6 }, { "Right", 7 },
            { "L1", 8 }, { "R1", 9 }, { "L2", 10 }, { "R2", 11 }, { "L3", 12 }, { "R3", 13 },
            { "CenterLeft", 14 }, { "CenterRight", 15 }, { "Home", 16 }, { "TouchpadButton", 17 } };
        static uint botoes;
        static Vector2 esquerdo, direito;

#if FANTASIAN_VITA
        // Botoes 0-11 do player PSP2: X, O, quadrado, triangulo, L, R, Select, Start, cima, direita, baixo, esquerda.
        static readonly int[] mapa = { 0, 1, 2, 3, 8, 9, 14, 15, 4, 7, 5, 6 };
#else
        // Controle XInput no Windows; o direcional e L2/R2 sao eixos.
        static readonly int[] mapa = { 0, 1, 2, 3, 8, 9, 14, 15, 12, 13 };
#endif

        // Le tudo uma vez e devolve o nome do controle, ou null sem controle.
        internal static string Atualizar() {
#if FANTASIAN_VITA
            string nome = "Sony PS Vita";   // "Sony" faz o jogo usar os icones de PlayStation
#else
            string nome = null;
            foreach (var n in Input.GetJoystickNames()) if (!string.IsNullOrEmpty(n)) { nome = n; break; }
#endif
            uint b = 0;
            for (int i = 0; i < mapa.Length; i++)
                if (Input.GetKey((KeyCode)((int)KeyCode.JoystickButton0 + i))) b |= 1u << mapa[i];
#if FANTASIAN_VITA
            // L2/R2: metade esquerda/direita do painel traseiro. L3/R3 ficam sem botao.
            float largura = PSVitaInput.secondaryTouchWidth;
            for (int i = 0, n = PSVitaInput.touchCountSecondary; i < n; i++) {
                Touch t = PSVitaInput.GetSecondaryTouch(i);
                if (t.phase == TouchPhase.Ended || t.phase == TouchPhase.Canceled) continue;
                b |= 1u << (t.position.x < largura * 0.5f ? 10 : 11);
            }
#else
            float h = Input.GetAxisRaw("Joy1Axis6"), v = Input.GetAxisRaw("Joy1Axis7");
            if (v > 0.5f) b |= 1u << 4; if (v < -0.5f) b |= 1u << 5;
            if (h < -0.5f) b |= 1u << 6; if (h > 0.5f) b |= 1u << 7;
            if (Input.GetAxisRaw("Joy1Axis9") > 0.4f) b |= 1u << 10;
            if (Input.GetAxisRaw("Joy1Axis10") > 0.4f) b |= 1u << 11;
#endif
            botoes = b | Injetor.Botoes;
            // Eixos sem zona morta do InputManager do proprio jogo; na Unity, para baixo e positivo.
            esquerdo = Zerar(new Vector2(Input.GetAxisRaw("Joy1Axis1"), -Input.GetAxisRaw("Joy1Axis2"))); if (Injetor.Eixo != Vector2.zero) esquerdo = Injetor.Eixo;
            direito = Zerar(new Vector2(Input.GetAxisRaw("Joy1Axis4"), -Input.GetAxisRaw("Joy1Axis5")));
            return nome;
        }

        internal static Vector2 Zerar(Vector2 v) {
            float m = v.magnitude;
            if (m <= Zona) return Vector2.zero;
            return v * (Mathf.Min((m - Zona) / (1f - Zona - Borda), 1f) / m);
        }

        internal static bool Botao(string nome) { int i; return bits.TryGetValue(nome, out i) && (botoes & (1u << i)) != 0; }

        internal static float Eixo(string nome) {
            switch (nome) {
                case "LeftStickX": return esquerdo.x;
                case "LeftStickY": return esquerdo.y;
                case "RightStickX": return direito.x;
                case "RightStickY": return direito.y;
            }
            return 0f;
        }
    }
}
