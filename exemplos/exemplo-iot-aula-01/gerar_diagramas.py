"""Gera os diagramas SVG do exemplo (formato largo 1360 x ~500, texto >= 22 px, só vinho e laranja).

Uso: python3 exemplos/exemplo-iot-aula-01/gerar_diagramas.py
Edite as funções abaixo e rode de novo; os SVGs vão para assets/.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diag_base import (A, AL, D, INK, K, L, M, MUT, P, W, bolinha, linhas, rect, seta, svg, tit,  # noqa: E402
                  tx)

DEST = Path(__file__).resolve().parent / "assets"


# 1 · a cena: o prédio e a linha do tempo da falha --------------------------------
def cena():
    c = []
    # prédio
    c.append(tit(260, 36, "Edifício Tocantins", 30, M))
    c.append(tx(260, 66, "12 andares · 38 salas · Imperatriz (MA)", 22, 600, MUT))
    c.append(rect(40, 150, 440, 330, L, 14, M, 4))
    for r in range(7):
        for k in range(5):
            quente = r < 3 and k in (1, 3)
            c.append(rect(66 + k * 82, 170 + r * 44, 50, 28, A if quente else W, 6, M, 2))
    c.append(rect(160, 96, 200, 54, D, 10))
    c.append(tit(260, 132, "CHILLER", 26, W))
    c.append(f'<circle cx="372" cy="100" r="26" fill="{A}"/>' + tit(372, 111, "!", 32, INK))
    c.append(f'<path d="M110 140 q10 -22 0 -40 M410 140 q10 -22 0 -40" fill="none" stroke="{A}" '
             f'stroke-width="5" stroke-linecap="round"/>')
    # linha do tempo
    eventos = [("14:12", "O chiller desarma com 36 °C lá fora", A),
               ("14:40", "Inquilinos ligam para a portaria", K),
               ("15:35", "O chamado chega à Alfa e o técnico sai", K),
               ("17:20", "Peça trocada: o ar volta", L)]
    c.append(f'<path d="M640 70 V402" stroke="{MUT}" stroke-width="4" stroke-dasharray="3 10" stroke-linecap="round"/>')
    for i, (h, t, cor) in enumerate(eventos):
        y = 92 + i * 100
        c.append(f'<circle cx="640" cy="{y}" r="16" fill="{M}"/>')
        c.append(rect(680, y - 34, 112, 68, cor, 16))
        c.append(tit(736, y + 10, h, 30, INK))
        c.append(tx(814, y + 9, t, 26, 600, INK, "start"))
    c.append(rect(600, 452, 760, 66, D, 33))
    c.append(tit(980, 497, "3 h 08 min sem ar, e a Alfa só soube por telefone", 26, A))
    return svg(1360, 530, "".join(c))


# 2 · hoje (reativo) × com IoT (preditivo) ----------------------------------------
def hoje():
    c = []
    lane1 = [("Falha", "o chiller para", "14:12"), ("Percepção", "a sala esquenta", "14:40"),
             ("Aviso", "portaria liga", "15:35"), ("Visita", "técnico chega", "16:45"),
             ("Conserto", "peça trocada", "17:20")]
    lane2 = [("Sentir", "vibração e calor", "dias antes"), ("Comunicar", "Wi-Fi e MQTT", "segundos"),
             ("Decidir", "vê a tendência", "segundos"), ("Alertar", "chama o técnico", "minutos"),
             ("Agir", "troca planejada", "sem parada")]
    c.append(tit(0, 34, "Hoje: reativo. O inquilino é o sensor.", 30, M, "start"))
    c.append(tit(0, 296, "Com IoT: preditivo. O sensor avisa antes.", 30, M, "start"))
    for lane, y, fill, cor, hora_cor in ((lane1, 56, L, INK, MUT), (lane2, 318, M, W, MUT)):
        for i, (a, b, h) in enumerate(lane):
            x = i * 282
            c.append(rect(x, y, 236, 150, fill, 20, M if fill == L else None, 3))
            c.append(bolinha(x + 36, y + 36, str(i + 1), 20))
            c.append(tit(x + 118, y + 84, a, 28, cor))
            c.append(tx(x + 118, y + 118, b, 22, 400, cor))
            c.append(tx(x + 118, y + 188, h, 26, 800, hora_cor))
            if i < 4:
                c.append(seta(f"M{x + 242} {y + 75} H{x + 274}"))
    return svg(1380, 560, "".join(c))


# 3 · ciclo da IoT ----------------------------------------------------------------
def ciclo():
    c = [f'<g fill="none" stroke="{K}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round">'
         '<path d="M290 150h150M422 128l22 22-22 22"/><path d="M650 150h150M782 128l22 22-22 22"/>'
         '<path d="M1010 150h150M1142 128l22 22-22 22"/></g>']
    cores = [M, P, D, A]
    xs = [180, 540, 900, 1260]
    for x, cor in zip(xs, cores):
        c.append(f'<circle cx="{x}" cy="150" r="104" fill="{cor}"/>')
    # 1 termistor
    c.append(f'<g transform="translate(180 150)"><rect x="-9" y="-62" width="18" height="76" rx="9" fill="none" '
             f'stroke="#fff" stroke-width="8"/><circle cx="0" cy="40" r="25" fill="#fff"/>'
             f'<rect x="-5" y="-26" width="10" height="64" fill="{A}"/></g>')
    # 2 wifi
    c.append(f'<g transform="translate(540 150)" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round">'
             '<path d="M-62-14a88 88 0 0 1 124 0"/><path d="M-40 12a54 54 0 0 1 80 0"/>'
             '<path d="M-18 38a22 22 0 0 1 36 0"/></g><circle cx="540" cy="198" r="10" fill="#fff"/>')
    # 3 nuvem
    c.append(f'<g transform="translate(900 150)"><path d="M-52 24a30 30 0 0 1-3-60 44 44 0 0 1 84 6 26 26 0 0 1-2 54z" '
             f'fill="#fff"/><path d="M-14 4 4-18l14 22 18-30" fill="none" stroke="{A}" stroke-width="9" '
             'stroke-linecap="round" stroke-linejoin="round"/></g>')
    # 4 ventilador
    c.append(f'<g transform="translate(1260 150)"><circle r="50" fill="none" stroke="{INK}" stroke-width="9"/>'
             f'<g fill="{INK}"><path d="M0-10c6-30 36-30 36-8 0 12-14 20-36 8z"/>'
             '<path d="M10 0c26 12 18 40-2 36-12-4-14-20 2-36z" transform="rotate(5)"/>'
             '<path d="M-10 0c-26 12-18 40 2 36 12-4 14-20-2-36z" transform="rotate(-5)"/></g>'
             f'<circle r="9" fill="{A}" stroke="{INK}" stroke-width="4"/></g>')
    textos = [("1 · Sentir", ["Termistor mede", "<tspan font-weight=\"800\" fill=\"" + M + "\">31,8 °C</tspan> na sala de servidores"]),
              ("2 · Comunicar", ["Wi-Fi e MQTT levam", "o dado até a nuvem"]),
              ("3 · Decidir", ["Regra: acima de 30 °C", "é <tspan font-weight=\"800\" fill=\"" + M + "\">alerta</tspan>"]),
              ("4 · Agir", ["Liga o ar reserva e", "avisa o técnico"])]
    for x, (t, ls) in zip(xs, textos):
        c.append(tit(x, 312, t, 38, M))
        c.append(tx(x, 352, ls[0], 26))
        c.append(tx(x, 386, ls[1], 26))
    c.append(f'<path d="M1260 420V470H180V422" fill="none" stroke="{M}" stroke-width="5" stroke-dasharray="4 14" '
             'stroke-linecap="round"/>')
    c.append(f'<path d="M158 442l22-24 22 24" fill="none" stroke="{M}" stroke-width="8" stroke-linecap="round" '
             'stroke-linejoin="round"/>')
    c.append(rect(400, 440, 560, 56, W, 28, M, 3))
    c.append(tx(680, 477, "o ciclo nunca para: o sensor mede de novo", 26, 700, M))
    return svg(1360, 510, "".join(c)).replace('viewBox="0 0 1360 510"', 'viewBox="-30 0 1480 510"')


# 4 · seis blocos, com o exemplo do prédio ----------------------------------------
def seis_blocos():
    itens = [("Identificação", "nome único na rede", "sensor SALA8-T01"),
             ("Sensoriamento e atuação", "mede e age no mundo físico", "termistor e relé do ar reserva"),
             ("Comunicação", "leva o dado até a nuvem", "Wi-Fi e MQTT"),
             ("Computação", "processa e decide", "ESP32 aplica a regra"),
             ("Serviços", "transforma o dado em serviço", "painel e alerta ao técnico"),
             ("Semântica", "dá significado ao dado", "27,4 °C = sala de servidores")]
    c = []
    for i, (nome, def_, ex) in enumerate(itens):
        x = (i % 3) * 462
        y = (i // 3) * 250
        c.append(rect(x, y, 436, 226, L, 22, M, 3))
        c.append(rect(x, y, 436, 78, M, 22))
        c.append(rect(x, y + 40, 436, 38, M, 0))
        c.append(bolinha(x + 38, y + 39, str(i + 1), 22))
        c.append(tit(x + 74, y + 49, nome, 26 if len(nome) > 16 else 30, W, "start"))
        c.append(tx(x + 24, y + 124, def_, 25, 400, INK, "start"))
        c.append(tx(x + 24, y + 164, "No prédio:", 22, 800, MUT, "start"))
        c.append(tx(x + 24, y + 200, ex, 25, 800, M, "start"))
    return svg(1360, 480, "".join(c))


# 5 · anatomia do dispositivo -----------------------------------------------------
def dispositivo():
    c = []
    c.append(rect(500, 130, 360, 220, M, 26))
    c.append(tit(680, 200, "Cérebro", 38, A))
    c.append(tit(680, 250, "ESP32", 36, W))
    c.append(tx(680, 292, "roda o seu código", 24, 400, W))
    c.append(tx(680, 324, "240 MHz · 520 KB de RAM", 22, 400, W))
    # sensor
    c.append(rect(10, 170, 340, 140, L, 22, M, 3))
    c.append(tit(180, 224, "Sensor", 34, M))
    c.append(tx(180, 262, "termistor mede", 24))
    c.append(tx(180, 294, "a temperatura", 24))
    c.append(seta("M356 240 H494", 5))
    c.append(tx(425, 224, "ADC", 24, 800, M))
    # atuador
    c.append(rect(1010, 170, 340, 140, A, 22))
    c.append(tit(1180, 224, "Atuador", 34, INK))
    c.append(tx(1180, 262, "relé liga o", 24, 600, INK))
    c.append(tx(1180, 294, "ar reserva", 24, 600, INK))
    c.append(seta("M866 240 H1004", 5))
    c.append(tx(935, 224, "GPIO", 24, 800, M))
    # rádio
    c.append(rect(500, 0, 360, 84, P, 22))
    c.append(tit(680, 40, "Rádio", 30, W))
    c.append(tx(680, 70, "Wi-Fi e MQTT", 22, 400, W))
    c.append(seta("M680 126 V92", 5))
    c.append(seta("M720 92 V126", 5))
    # energia
    c.append(rect(500, 400, 360, 90, D, 22))
    c.append(tit(680, 442, "Energia", 30, A))
    c.append(tx(680, 474, "fonte 5 V ou bateria", 22, 400, W))
    c.append(seta("M680 396 V356", 5))
    c.append(tx(930, 440, "quanto mais o rádio transmite,", 24, 700, M, "start"))
    c.append(tx(930, 474, "menos a bateria dura", 24, 700, M, "start"))
    return svg(1360, 500, "".join(c))


# 6 · três camadas ----------------------------------------------------------------
def camadas3():
    c = []
    camadas = [("1 · Borda", ["perto do sensor:", "filtra e decide", "em milissegundos"], "gateway do 8º andar\naciona o ar reserva", L, INK, M),
               ("2 · Rede", ["leva o dado:", "Wi-Fi, 4G e MQTT", "até a plataforma"], "broker MQTT recebe\npredio/sala8/temp", K, INK, M),
               ("3 · Nuvem", ["guarda e analisa:", "histórico, painel", "e visão dos 120 prédios"], "painel da central\nda Alfa", M, W, A)]
    for i, (nome, ls, ex, fill, cor, destaque) in enumerate(camadas):
        x = i * 470
        c.append(rect(x, 10, 420, 360, fill, 26))
        c.append(bolinha(x + 44, 56, str(i + 1), 24))
        c.append(tit(x + 90, 70, nome[4:], 40, cor, "start"))
        c.append(linhas(x + 210, 140, ls, 26, cor, 36))
        c.append(rect(x + 30, 262, 360, 88, W if fill != M else D, 16))
        a, b = ex.split("\n")
        c.append(tx(x + 210, 296, a, 24, 800, M if fill != M else A))
        c.append(tx(x + 210, 328, b, 24, 600, INK if fill != M else W))
        if i < 2:
            c.append(seta(f"M{x + 426} 190 H{x + 464}", 5))
    c.append(tx(0, 410, "Sensores e atuadores ficam na base da borda; o dado sobe, a ordem desce.", 26, 700, M, "start"))
    c.append(tx(0, 450, "Exemplo: o alarme de 30 °C nasce na borda; a nuvem só compara os prédios.", 26, 600, MUT, "start"))
    return svg(1360, 470, "".join(c))


# 7 · MQTT: publicar e assinar ----------------------------------------------------
def mqtt():
    c = []
    c.append(rect(0, 120, 320, 200, L, 24, M, 3))
    c.append(tit(160, 178, "Publicador", 34, M))
    c.append(tx(160, 224, "sensor SALA8-T01", 25, 700, INK))
    c.append(tx(160, 260, "ESP32 e termistor", 24))
    c.append(tx(160, 296, "lê 31,8 °C", 24, 800, M))
    c.append(seta("M328 220 H482", 5))
    c.append(tx(405, 196, "PUBLICA", 22, 800, M))
    c.append(rect(490, 90, 380, 260, M, 28))
    c.append(tit(680, 150, "Broker MQTT", 36, W))
    c.append(tx(680, 194, "recebe e repassa", 24, 400, W))
    c.append(tx(680, 226, "as mensagens por tópico", 24, 400, W))
    c.append(rect(520, 266, 320, 56, D, 28))
    c.append(tx(680, 303, "predio/sala8/temp", 25, 800, A))
    subs = [("Painel da central", "mostra 31,8 °C"), ("Regra de alerta", "acima de 30 °C: alerta"),
            ("Banco de histórico", "grava a série no tempo")]
    caminhos = ["M878 220 C960 220 960 65 1034 65", "M878 220 H1034", "M878 220 C960 220 960 375 1034 375"]
    for i, ((a, b), d) in enumerate(zip(subs, caminhos)):
        y = 10 + i * 155
        c.append(rect(1040, y, 320, 110, L, 22, M, 3))
        c.append(tit(1200, y + 48, a, 28, M))
        c.append(tx(1200, y + 86, b, 23, 600, INK))
        c.append(seta(d, 5))
    c.append(f'<text x="962" y="252" text-anchor="middle" font-size="22" font-weight="800" fill="{M}" '
             f'stroke="{L}" stroke-width="9" paint-order="stroke" stroke-linejoin="round">ASSINAM</text>')
    c.append(tx(0, 420, "O sensor não sabe quem lê: a Alfa acrescenta assinantes sem mexer no aparelho.", 26, 700, M, "start"))
    c.append(tx(0, 458, "Tópico é o endereço da mensagem; o broker é o intermediário entre quem publica e quem assina.", 26, 600, MUT, "start"))
    return svg(1360, 480, "".join(c))


# 8 · funil de dados na borda -----------------------------------------------------
def funil():
    c = []
    c.append(rect(0, 120, 300, 200, L, 24, M, 3))
    c.append(tit(150, 190, "Câmera do hall", 30, M))
    c.append(tx(150, 232, "1080p · 4 Mbps", 25, 700, INK))
    c.append(tx(150, 268, "vídeo contínuo", 24))
    c.append(rect(306, 175, 264, 90, A))
    c.append(tit(438, 150, "43 GB por dia", 30, M))
    c.append(tx(438, 304, "todo o vídeo", 24, 600, INK))
    c.append(rect(570, 100, 300, 240, M, 26))
    c.append(tit(720, 158, "Gateway", 36, W))
    c.append(tx(720, 198, "na borda: detecta", 24, 400, W))
    c.append(tx(720, 230, "eventos e descarta", 24, 400, W))
    c.append(rect(600, 268, 240, 54, D, 27))
    c.append(tx(720, 304, "−99,99 % de tráfego", 23, 800, A))
    c.append(rect(876, 218, 150, 4, A, 2))
    c.append(seta("M1020 220 H1052", 5))
    c.append(tit(972, 190, "0,3 MB/dia", 26, M))
    c.append(tx(972, 262, "só eventos", 24, 600, INK))
    c.append(rect(1060, 120, 300, 200, D, 24))
    c.append(tit(1210, 190, "Nuvem", 34, A))
    c.append(tx(1210, 232, "guarda os eventos", 25, 400, W))
    c.append(tx(1210, 268, "e compara os prédios", 25, 400, W))
    c.append(tx(0, 400, "Conta 1: 4 Mbps × 86 400 s ÷ 8 ≈ 43 GB por dia", 26, 700, M, "start"))
    c.append(tx(0, 438, "Conta 2: 200 B × 1 440 eventos por dia ≈ 0,3 MB por dia", 26, 700, M, "start"))
    c.append(tx(0, 476, "Valores ilustrativos: câmeras reais comprimem o vídeo e variam a taxa.", 24, 600, MUT, "start"))
    return svg(1360, 500, "".join(c))


# 9 · mapa dos serviços possíveis para a Alfa -----------------------------------------
def mapa_servicos():
    cols = [(0, 290, "Serviço"), (300, 350, "O que mede"), (660, 380, "Onde decide"), (1050, 310, "Maior limitação")]
    linhas_ = [(["Climatização", "preditiva"], ["vibração e temperatura", "do chiller"],
                ["Borda: dispara o alarme", "Nuvem: vê a tendência"], ["Falso alarme e", "custo dos sensores"]),
               (["Energia e", "consumo"], ["medidores de", "cada andar"],
                ["Nuvem: compara", "os 120 prédios"], ["Privacidade do consumo", "dos inquilinos"]),
               (["Acesso e", "segurança"], ["câmera do hall", "e catraca"],
                ["Borda: filtra o vídeo", "43 GB viram 0,3 MB"], ["Segurança: senha", "de fábrica (Mirai)"]),
               (["Elevadores"], ["acelerômetro e", "contador de viagens"],
                ["Borda: parada de segurança", "mesmo sem internet"], ["Responsabilidade e", "dependência da rede"])]
    c = []
    for x, w, nome in cols:
        c.append(rect(x, 0, w, 62, M, 16))
        c.append(tit(x + w / 2, 41, nome, 28, W))
    for i, cel in enumerate(linhas_):
        y = 78 + i * 100
        for j, (x, w, _) in enumerate(cols):
            fill = A if j == 0 else (L if i % 2 == 0 else W)
            c.append(rect(x, y, w, 88, fill, 16, M, 2))
            ls = cel[j]
            if len(ls) == 1:
                c.append(tit(x + w / 2, y + 54, ls[0], 28, INK))
            else:
                peso = 800 if j == 0 else 600
                for k, s in enumerate(ls):
                    if j == 0:
                        c.append(tit(x + w / 2, y + 38 + k * 34, s, 27, INK))
                    else:
                        c.append(tx(x + w / 2, y + 38 + k * 34, s, 24, peso, INK))
    return svg(1360, 490, "".join(c))


SAIDAS = {"diag-cena-edificio.svg": cena, "diag-hoje-vs-iot.svg": hoje, "diag-ciclo-iot.svg": ciclo,
          "diag-6-blocos.svg": seis_blocos, "diag-anatomia-dispositivo.svg": dispositivo,
          "diag-3-camadas.svg": camadas3, "diag-mqtt.svg": mqtt, "diag-funil-dados.svg": funil,
          "diag-mapa-servicos.svg": mapa_servicos}

if __name__ == "__main__":
    for nome, fn in SAIDAS.items():
        (DEST / nome).write_text(fn(), encoding="utf-8")
        print("ok", nome)
