---
titulo: "Aplicações de Cloud, IoT e Indústria 4.0 — Aula 01"
subtitulo: "Semana 1 · Conceitos fundamentais de IoT e arquiteturas"
style: aula
tema:
  brand: "#88005b"
  highlight: "#ffa21c"
  rodape: "ARA0058 — Cloud, IoT e Indústria 4.0"
autor: "Prof. MSc. João Lucas Oliveira"
instituicao: "Centro Universitário UniFacimp Wyden"
data: "Semestre letivo"
---

<!-- widget: cover -->

![UniFacimp Wyden](logo.svg){: .logo}

![](foto-carro-lidar.jpg)

# Aplicações de Cloud, IoT e Indústria 4.0

### Aula 1 — A coisa que derrubou a internet

**ARA0058** · Engenharia & Computação

Prof. MSc. João Lucas Oliveira · PBL + Extensão

<small class="credit">Foto: 9yz · CC BY 4.0 · Wikimedia Commons</small>

<!-- notes -->
**19:15–19:18 (3 min)** Boas-vindas. Combine: hoje a aula é uma história em quatro atos e termina com a equipe de vocês formada.
<!-- /notes -->

---

<!-- widget: hero -->

![](foto-camera-ip.jpg)

#### 21 de outubro de 2016

## A internet caiu numa sexta de manhã. O culpado estava pendurado num poste.

Twitter, Netflix, Spotify, GitHub e Reddit saíram do ar para milhões de pessoas.

<small class="credit">Foto: Acabashi · CC BY-SA 4.0 · Wikimedia Commons</small>

<!-- notes -->
**19:18–19:21 (3 min)** Gancho. Pergunte: "Quem aqui já ficou sem Netflix ou Spotify e achou que era o Wi-Fi de casa?" Deixe o silêncio trabalhar e só depois revele: não era o Wi-Fi, era uma câmera de segurança como esta.
<!-- /notes -->

---

<!-- widget: stats cols=3 kicker="O ataque do Mirai"-->

## Nenhuma falha sofisticada: bastou testar 62 senhas de fábrica

O malware **Mirai** vasculhou a internet atrás de câmeras, DVRs e roteadores e tentou entrar com logins como `admin / admin`.

- **62**
  pares de usuário e senha de fábrica no código do Mirai
- **600 mil**
  dispositivos sequestrados no pico da botnet
- **1,2 Tbps**
  de tráfego estimado contra o provedor de DNS Dyn

<small class="credit">Fonte: Antonakakis et al., “Understanding the Mirai Botnet”, USENIX Security 2017</small>

<!-- notes -->
**19:21–19:25 (4 min)** O ponto não é o número: é a banalidade. Ninguém quebrou criptografia; a porta estava destrancada. Plante a pergunta que a aula inteira responde: *como uma "coisa" chega a esse ponto?*
<!-- /notes -->

---

<!-- widget: quote -->

> Quantos objetos conectados à internet existem agora, perto de você?
>
> Conte e anote: voltamos a esse número no fim da aula.

<!-- notes -->
**19:25–19:28 (3 min)** Dinâmica rápida. Peça para contarem relógio, TV, roteador, lâmpada, caixa de som, carro, câmera, geladeira... Anote o maior número na lousa.
<!-- /notes -->

---

<!-- widget: stats cols=3 kicker="Ato 1 · A escala" -->

## Já existem mais “coisas” conectadas do que pessoas no planeta

- **21,1 bi**
  dispositivos IoT conectados no fim de 2025
- **≈ 8 bi**
  pessoas vivendo no planeta
- **39 bi**
  dispositivos IoT previstos para 2030

<small class="credit">Fonte: IoT Analytics, State of IoT 2025</small>

<!-- notes -->
**19:28–19:30 (2 min)** Compare com o número da turma. Cada "coisa" é uma superfície de ataque *e* uma oportunidade de emprego.
<!-- /notes -->

---

<!-- widget: agenda kicker="O roteiro de hoje" -->

## Esta noite é uma história em quatro atos
1. **19:30** Ato 1 · O que é uma “coisa” conectada, de onde veio e onde trabalha
2. **19:55** Ato 2 · Anatomia: dispositivo, três camadas e os trade-offs que a engenharia precisa decidir
3. **20:35** Intervalo de 15 minutos
4. **20:50** Ato 3 · Quando a coisa vira arma: OWASP IoT Top 10 e o caso Mirai por dentro
5. **21:05** Ato 4 · Sua vez: projeto de extensão PBL, equipes e primeiro tema

<!-- notes -->
**19:30 (1 min)** Objetivos da Semana 1: (1) definir IoT e identificar seus blocos; (2) classificar a arquitetura em 3 camadas e justificar trade-offs; (3) reconhecer riscos do OWASP IoT Top 10; (4) formar equipes e escolher o tema de extensão.
<!-- /notes -->

---

<!-- widget: chapter n=1 -->

![](foto-relogio.jpg)

#### Ato 1

## O que é uma “coisa” conectada?

De um relógio de pulso a uma colheitadeira: tudo que sente, fala e age.

<small class="credit">Foto: William Hook · CC BY-SA 2.0 · Wikimedia Commons</small>

---

<!-- widget: visual kicker="Ato 1 · Definição" -->

## IoT é um ciclo: sentir, comunicar, decidir e agir

![Ciclo IoT em quatro etapas](diag-ciclo-iot.svg)

Exemplo: a câmara fria de uma padaria em Imperatriz

<!-- notes -->
**19:32–19:40 (8 min)** Defina IoT sem jargão: objetos físicos que medem, conversam pela rede e agem. Percorra as quatro etapas com o exemplo da câmara fria e mostre que o ciclo nunca para: o sensor mede de novo após a ação.
<!-- /notes -->

---

<!-- widget: timeline cols=5 kicker="Ato 1 · História" -->

## A ideia tem 25 anos, mas só decolou quando sensores e nuvem ficaram baratos
1. **1999**
   *Kevin Ashton* usa a expressão “Internet of Things” ao propor etiquetas RFID na cadeia de suprimentos
2. **2008**
   *Mais coisas que pessoas.* Pela primeira vez há mais objetos conectados que gente, segundo a Cisco
3. **2015**
   *Nuvem entra no jogo.* AWS, Azure e Google lançam plataformas gerenciadas de IoT
4. **2016**
   *Mirai.* O primeiro grande ataque feito por dispositivos IoT mostra o custo de ignorar segurança
5. **2020+**
   *Borda, 5G e IA.* Processamento perto do sensor e modelos embarcados (TinyML)

<!-- notes -->
**19:40–19:46 (6 min)** Conte como uma história: RFID → smartphone barato → nuvem pública → incidente → borda. A cada marco, pergunte "o que ficou barato aqui?".
<!-- /notes -->

---

<!-- widget: cards cols=4 kicker="Ato 1 · Onde trabalha (1/2)" -->

## IoT já está no seu dia a dia, em casa, no pulso, na rua e no campo

- ![](foto-casa.jpg)

    **Smart Home**

    Termostatos e luzes que aprendem a rotina e cortam consumo.

- ![](foto-relogio.jpg)

    **Wearables**

    Pulso e oxigenação medidos o dia todo, com alerta de arritmia.

- ![](foto-carro-lidar.jpg)

    **Smart Cars**

    Lidar, câmeras e telemetria: o carro enxerga e conversa com a via.

- ![](foto-fazenda.jpg)

    **Smart Farming**

    Sensores no trator e no solo ajustam adubo e irrigação metro a metro.

<small class="credit">Fotos: Wikimedia Commons · autores no último slide</small>

<!-- notes -->
**19:46–19:51 (5 min)** Peça a cada vertical um exemplo real que o aluno já usou. Smart Farming conecta com a economia da região.
<!-- /notes -->

---

<!-- widget: cards cols=4 kicker="Ato 1 · Onde trabalha (2/2)" -->

## ...e também sustenta a infraestrutura invisível: loja, rede elétrica, cidade e hospital

- ![](foto-varejo-etiqueta.jpg)

    **Smart Retail**

    Etiquetas eletrônicas e RFID mantêm preço e estoque sempre certos.

- ![](foto-rede-medidor.jpg)

    **Smart Grids**

    Medidores inteligentes leem o consumo à distância e localizam perdas.

- ![](foto-smart-city-radar.jpg)

    **Smart Cities**

    Radares e sensores ajustam semáforos conforme o fluxo real.

- ![](foto-saude-bomba.jpg)

    **Healthcare**

    Bombas de infusão conectadas registram cada dose administrada.

<small class="credit">Fotos: Wikimedia Commons · autores no último slide</small>

<!-- notes -->
**19:51–19:55 (4 min)** Essas 8 verticais serão as opções de tema do projeto PBL (Ato 4). Peça para já irem pensando em qual chamou atenção.
<!-- /notes -->

---

<!-- widget: chapter n=2 -->

![](foto-esp32.jpg)

#### Ato 2

## Anatomia de um sistema IoT

Do chip de poucos dólares até o painel na nuvem.

<small class="credit">Foto: Ubahnverleih · CC0 · Wikimedia Commons</small>

---

<!-- widget: cards cols=3 kicker="Ato 2 · Referência SBC" -->

## Todo sistema IoT, de um relógio a uma plataforma de petróleo, usa os mesmos 6 blocos
- :icon[material-symbols:badge] **1 · Identificação**  
    Nome único na rede: RFID, NFC, UUID e IPv6.
- :icon[material-symbols:sensors] **2 · Sensoriamento e atuação**  
    Mede temperatura e umidade; aciona relés e motores.
- :icon[material-symbols:wifi] **3 · Comunicação**  
    Wi-Fi, Bluetooth BLE, IEEE 802.15.4 e LoRaWAN.
- :icon[material-symbols:memory] **4 · Computação**  
    Microcontroladores, SoCs e FPGAs rodando o algoritmo.
- :icon[material-symbols:cloud] **5 · Serviços**  
    Transformam o objeto físico em um objeto virtual consultável.
- :icon[material-symbols:psychology] **6 · Semântica**  
    Dá significado aos dados para que sistemas diferentes se entendam.

<small class="credit">Referência: Santos, Loureiro et al., Internet das Coisas: da Teoria à Prática, SBRC/SBC 2016</small>

<!-- notes -->
**19:58–20:04 (6 min)** Mapeie o exemplo da câmara fria nos 6 blocos: quem identifica? quem mede? quem comunica? Isso fixa o vocabulário da disciplina.
<!-- /notes -->

---

<!-- widget: visual kicker="Ato 2 · O dispositivo" -->

## Um dispositivo IoT é um minicomputador com cinco partes: sensor, cérebro, rádio, atuador e energia

![Diagrama de blocos de um dispositivo IoT](diag-anatomia-dispositivo.svg)

A bateria dimensiona tudo: quanto mais o rádio transmite, menos o dispositivo dura

<!-- notes -->
**20:04–20:10 (6 min)** Siga o caminho: grandeza física → ADC → ESP32 → rádio. Energia é o limite: projete para dormir e acordar só quando necessário.
<!-- /notes -->

---

<!-- widget: media side=left fit=contain kicker="Ato 2 · O cérebro" -->

![](foto-esp32.jpg)

## O ESP32 custa o preço de um lanche e traz Wi-Fi, Bluetooth e dezenas de pinos

- CPU de dois núcleos a **240 MHz** e **520 KB** de RAM
- **Wi-Fi + BLE** integrados, sem módulo extra
- Dezenas de pinos **GPIO** para sensores e atuadores
- Em *deep sleep* consome na casa dos **10 µA**
- É o hardware que usaremos nos laboratórios

<small class="credit">Foto: Ubahnverleih · CC0 · Wikimedia Commons</small>

<!-- notes -->
**20:10–20:14 (4 min)** Se tiver uma placa, passe pela sala. Reforce: o código será em Python (MicroPython e pyserial).
<!-- /notes -->

---

<!-- widget: visual kicker="Ato 2 · Arquitetura" -->

## Os dados sobem por três camadas: borda, rede e nuvem

![Arquitetura IoT em três camadas](diag-3-camadas.svg)

Esqueleto de todas as aulas do semestre · referência ISO/IEC 30141:2018

<!-- notes -->
**20:14–20:22 (8 min)** Este é o slide-âncora do semestre. Cada aula futura se encaixa em uma camada. Peça para localizarem onde está o Python em cada uma.
<!-- /notes -->

---

<!-- widget: flow cols=5 kicker="Ato 2 · A jornada de um dado" -->

## Acompanhe uma leitura de 27,4 °C do sensor até o painel em poucos instantes
1. :icon[material-symbols:thermostat] **Medir**  
   O termistor muda a tensão; o ADC vira número.
2. :icon[material-symbols:data-object] **Empacotar**  
   O ESP32 monta o pacote JSON `{"t": 27.4}`
3. :icon[material-symbols:send] **Publicar**  
   MQTT envia ao tópico `loja/camara/temp`.
4. :icon[material-symbols:database] **Guardar**  
   O broker entrega e o banco grava a série temporal.
5. :icon[material-symbols:monitoring] **Mostrar**  
   O painel exibe e a regra dispara o alerta.

<!-- notes -->
**20:22–20:28 (6 min)** Faça a turma "ser o pacote": cada aluno de uma fileira é uma etapa. Pergunte onde o dado pode se perder (Wi-Fi caiu? broker fora?).
<!-- /notes -->

---

<!-- widget: default kicker="Ato 2 · Trade-offs" -->

## Toda escolha de conectividade troca alcance, consumo e velocidade

| Tecnologia | Alcance | Consumo | Velocidade | Use quando... |
|---|---|---|---|---|
| **Wi-Fi** | dezenas de metros | alto | Mbps a centenas de Mbps | há tomada e roteador: casa, escritório |
| **Bluetooth LE** | 10 a 100 m | muito baixo | ~1 Mbps | wearables e beacons próximos do celular |
| **LoRaWAN** | 2 a 15 km | muito baixo (anos em bateria) | 0,3 a 50 kbps | campo, medidores e cidade, com pouco dado |
| **5G / LTE** | quilômetros | alto | até Gbps | veículos, indústria e vídeo em movimento |

<!-- notes -->
**20:28–20:34 (6 min)** Não existe tecnologia "melhor". Faça a pergunta: qual você escolheria para um sensor de umidade no meio de uma plantação sem energia elétrica?
<!-- /notes -->

---

<!-- widget: compare kicker="Ato 2 · Onde decidir" -->

## Decidir na borda ou na nuvem? Cada lado ganha em algo

### Borda (perto do sensor)

- Resposta em milissegundos
- Funciona mesmo sem internet
- Dado sensível não sai do local
- Menos tráfego e menor conta de nuvem

### Nuvem (datacenter)

- Poder para IA e grandes históricos
- Visão consolidada de várias unidades
- Fácil de escalar e atualizar
- Depende da rede e tem latência maior

<!-- notes -->
**20:34–20:35 (1 min)** Regra prática: decisões urgentes e filtros na borda; histórico, comparação e IA na nuvem.
<!-- /notes -->

---

<!-- widget: stats cols=3 kicker="Ato 2 · Prova numérica" -->

## Filtrar na borda: de 43 GB por dia para menos de 1 MB

Uma câmera 1080p a 4 Mbps enviando vídeo contínuo, contra um evento JSON de 200 bytes por minuto.

- **43 GB**
  por dia enviando todo o vídeo para a nuvem
- **0,3 MB**
  por dia enviando só os eventos detectados
- **−99,99 %**
  de tráfego e de custo de transmissão

<!-- notes -->
**Se sobrar tempo.** Mostre a conta: 4 Mbps × 86 400 s ÷ 8 ≈ 43 GB; 200 B × 1 440 min ≈ 0,3 MB. Hipótese ilustrativa, não medição.
<!-- /notes -->

---

<!-- widget: hero -->

![](foto-imperatriz-porto.jpg)

#### Intervalo · 15 minutos

## Voltamos às 20:50

Na volta: como uma câmera derrubou a internet e qual problema real de Imperatriz será o seu projeto.

<small class="credit">Foto: Dante Laurini Jr · CC BY-SA 4.0 · Wikimedia Commons</small>

<!-- notes -->
**20:35–20:50.** Confira presença e organize as fichas de equipe.
<!-- /notes -->

---

<!-- widget: chapter n=3 -->

![](foto-camera-ip.jpg)

#### Ato 3

## Quando a coisa vira arma

Voltamos à câmera do começo da aula.

<small class="credit">Foto: Acabashi · CC BY-SA 4.0 · Wikimedia Commons</small>

---

<!-- widget: cards cols=5 density=tight kicker="Ato 3 · OWASP IoT Top 10" -->

## As 10 falhas mais comuns em IoT: duas delas derrubaram a internet
1. **Senhas fracas ou fixas**  
   Credenciais adivináveis ou gravadas no firmware.
   {: .hot}
2. **Serviços de rede inseguros**  
   Portas abertas para a internet.
3. **Interfaces sem proteção**  
   APIs e apps sem autenticação robusta.
4. **Sem atualização segura**  
   Firmware sem assinatura ou sem OTA.
5. **Componentes desatualizados**  
   Bibliotecas antigas e vulneráveis.
6. **Privacidade insuficiente**  
   Dados pessoais sem proteção (LGPD).
7. **Dados sem criptografia**  
   Tráfego e armazenamento sem TLS.
8. **Sem gestão do parque**  
   Ninguém sabe quais dispositivos existem.
9. **Configuração padrão insegura**  
   Telnet e senha de fábrica ativos.
    {: .hot}
10. **Sem proteção física**  
    Portas de debug e UART expostas.

<small class="credit">Fonte: OWASP Internet of Things Top 10 (2018)</small>

<!-- notes -->
**20:50–20:56 (6 min)** Aponte os itens 1 e 9 (destacados): eles são o Mirai inteiro. Pergunte qual deles aparece nos projetos da turma.
<!-- /notes -->

---

<!-- widget: visual kicker="Ato 3 · O ataque" -->

## Em 21/10/2016, uma botnet de ~600 mil câmeras e roteadores inundou o Dyn e a web ficou sem DNS

![Topologia da botnet Mirai](diag-mirai-botnet.svg)

Sem DNS, o navegador não encontra o endereço do site, mesmo com o site funcionando

<!-- notes -->
**20:56–21:00 (4 min)** Explique DNS como lista telefônica. O alvo não foi o Twitter; foi o elo que todos usam.
<!-- /notes -->

---

<!-- widget: flow cols=4 kicker="Ato 3 · Como funcionou" -->

## O Mirai seguiu um roteiro de 4 passos, e nenhum exigiu genialidade
1. :icon[material-symbols:radar] **Varrer**  
   Testa endereços IP aleatórios com a porta Telnet aberta.
2. :icon[material-symbols:key] **Entrar**  
   Tenta 62 pares de usuário e senha de fábrica.
3. :icon[material-symbols:group-add] **Recrutar**  
   Instala-se no aparelho e espera ordens do servidor C&C.
4. :icon[material-symbols:bolt] **Atacar**  
   Todos os zumbis disparam tráfego contra o mesmo alvo.

<!-- notes -->
**21:00–21:03 (3 min)** A cada passo, pergunte "qual item do OWASP evitaria isto?" (1, 2 e 9).
<!-- /notes -->

---

<!-- widget: timeline cols=5 kicker="Ato 3 · Linha do tempo" -->

## Em 3 meses, do primeiro bot ao colapso do DNS, e depois o código foi aberto
1. **Ago**
   *1º/08/2016.* Primeiros bots detectados na internet
2. **Set**
   *20/09/2016.* Ataque de ~620 Gbps ao site do jornalista Brian Krebs
3. **Set**
   *30/09/2016.* Código-fonte do Mirai é publicado e vira base de variantes
4. **Out**
   *21/10/2016.* Dyn cai; Twitter, Netflix, Spotify e GitHub ficam fora do ar
5. **2017**
   *Dez/2017.* Três jovens se declaram culpados nos EUA

<small class="credit">Fontes: Krebs on Security · Antonakakis et al. (USENIX 2017) · U.S. DoJ</small>

<!-- notes -->
**21:03–21:05 (2 min)** Destaque que o código aberto fez o problema sobreviver aos criminosos presos.
<!-- /notes -->

---

<!-- widget: cards cols=5 density=big kicker="Ato 3 · Regra de ouro" -->

## Cinco regras de segurança valem para todo projeto desta disciplina
- :icon[material-symbols:key] **Senha única**  
    Nada de credencial de fábrica; cada dispositivo com a sua.
- :icon[material-symbols:lock] **Só TLS**  
    Use MQTTS sobre TLS 1.3. Nunca texto claro.
- :icon[material-symbols:system-update] **Atualize pelo ar**  
    Firmware assinado e OTA planejado desde o início.
- :icon[material-symbols:block] **Desligue o que não usa**  
    Sem Telnet, sem porta de debug aberta.
- :icon[material-symbols:admin-panel-settings] **Menor privilégio**  
    Cada dispositivo acessa só o tópico que precisa.

<!-- notes -->
**21:05 (fecha o Ato 3).** Essas cinco regras entram como critério de avaliação do protótipo.
<!-- /notes -->

---

<!-- widget: chapter n=4 -->

![](foto-imperatriz-beirario.jpg)

#### Ato 4

## Sua vez: o projeto de extensão

O laboratório é a cidade.

<small class="credit">Foto: MTur Destinos · domínio público · Wikimedia Commons</small>

---

<!-- widget: media side=right kicker="Ato 4 · Extensão" -->

![](foto-imperatriz-porto.jpg)

## Seu projeto resolve um problema real de Imperatriz e região

- **Parceiro real:** posto de saúde, horta, padaria, escola, cooperativa
- **Seu papel:** consultor técnico, do diagnóstico ao protótipo validado
- **Eixos:** energia e água, pequenos negócios, saúde e educação
- **Base legal:** Resolução CNE/CES nº 7/2018, a curricularização da extensão

<small class="credit">Foto: Dante Laurini Jr · CC BY-SA 4.0 · Wikimedia Commons</small>

<!-- notes -->
**21:05–21:09 (4 min)** Extensão transforma estudo em portfólio com depoimento de cliente real.
<!-- /notes -->

---

<!-- widget: cards cols=4 density=tight kicker="Ato 4 · Desafios" -->

## Oito desafios, uma escolha por equipe
- :icon[material-symbols:home] **Smart Home**  
    Como dar automação sem abrir portas para invasores e sem pesar na conta de luz?
- :icon[material-symbols:watch] **Wearables**  
    Que sensor biométrico vai além de contar passos e melhora a saúde?
- :icon[material-symbols:directions-car] **Smart Cars**  
    Como sensores e V2X reduzem acidentes e antecipam quebras?
- :icon[material-symbols:agriculture] **Smart Farming**  
    Como poupar água e insumo com sensores de solo e clima?
- :icon[material-symbols:shopping-cart] **Smart Retail**  
    Como evitar ruptura de gôndola e filas com RFID e sensores?
- :icon[material-symbols:bolt] **Smart Grids**  
    Como medição remota previne apagões e perdas na rede?
- :icon[material-symbols:location-city] **Smart Cities**  
    Como reduzir congestionamento e alagamento com dados em tempo real?
- :icon[material-symbols:local-hospital] **Healthcare**  
    Como monitorar pacientes e doses de medicamento com telemetria?

<!-- notes -->
**21:09–21:13 (4 min)** Leia os desafios em voz alta e mostre as fichas físicas. Cada equipe escolhe um.
<!-- /notes -->

---

<!-- widget: activity kicker="Ato 4 · Dinâmica" -->

## Em 12 minutos sua equipe define tema e parceiro
1. **Formem a equipe** · 2 min · 4 a 5 pessoas
2. **Escolham 1 dos 8 desafios** · 3 min · discussão e votação
3. **Nomeiem um parceiro real** · 3 min · alguém de Imperatriz
4. **Escrevam o problema em 2 frases** · 3 min · mensurável
5. **Pitch de 30 segundos** · 1 min · um porta-voz

> **Ficha de entrega**
>
> - Nome da equipe e matrículas
> - Vertical (1 a 8) e parceiro proposto
> - Problema em 2 frases
> - Modalidade: **A** oficina ou **B** protótipo
>
> *Exemplos de parceiro: posto de saúde (câmara fria), horta (irrigação), padaria (freezer)*

<!-- notes -->
**21:13–21:25 (12 min)** Circule pelas bancadas, recolha as fichas e ajude equipes presas na escolha do parceiro.
<!-- /notes -->

---

<!-- widget: timeline cols=4 kicker="Ato 4 · Avaliação" -->

## A nota se constrói em quatro marcos e termina em um Demo Day
1. **S4**
   *Diagnóstico · 2,0 pts.* Pesquisa e referencial da demanda do parceiro
2. **S8**
   *Plano de trabalho · 1,0 pt.* Cronograma, visitas e topologia técnica
3. **S13–15**
   *Mês de laboratório.* Sprints de bancada: prototipagem e testes de campo
4. **S16**
   *Demo Day · 7,0 pts.* Relatório (3,0) + relato de experiência (2,0) + seminário (2,0)

Nota final única = soma das etapas (máx. 10,0) · aprovação com 6,0 · presença mínima de 75%

<!-- notes -->
**21:25–21:27 (2 min)** Transparência total sobre a composição da nota.
<!-- /notes -->

---

<!-- widget: stats cols=3 kicker="Fechamento" -->

## Voltando ao número da lousa: o que levamos desta aula

- **Ciclo**
  Sentir, comunicar, decidir e agir, em três camadas e com trade-offs
- **Senha**
  Uma senha de fábrica bastou para derrubar a internet em 2016
- **Missão**
  Falar com o parceiro de Imperatriz e validar o tema da equipe

<!-- notes -->
**21:27–21:29 (2 min)** Retome o número de objetos contados no início. Peça para cada equipe contar quantos dispositivos o parceiro possui.
<!-- /notes -->

---

<!-- widget: cover -->

![UniFacimp Wyden](logo.svg){: .logo}

![](foto-raspberrypi.jpg)

# Próxima semana

### Laboratório 02 · Do sensor ao dado

Aquisição de sinais, leitura serial UART com `pyserial`, filtros de ruído e JSON em Python.

**Tragam:** notebook com Python 3 instalado e cabo USB.

<small class="credit">Foto: Laserlicht · CC BY-SA 4.0 · Wikimedia Commons</small>

<!-- notes -->
**21:29–21:30 (1 min)** Despedida e recolhimento das fichas.
<!-- /notes -->

---

<!-- widget: default kicker="Referências" -->

## Bibliografia e créditos das imagens

| Tipo | Referências |
|---|---|
| **Básica** | BANIN (2018) *Python 3: Conceitos e Aplicações* · SILVA et al. (2020) *Cloud Computing* · STEVAN JR. (2015) *Python e Arduino* |
| **Complementar** | KUROSE & ROSS (2013) *Redes de Computadores e a Internet* · TANENBAUM & STEEN (2007) *Sistemas Distribuídos* · SANTOS, LOUREIRO et al. (SBC 2016) *Internet das Coisas: da Teoria à Prática* |
| **Segurança IoT** | OWASP IoT Top 10 (2018) · ANTONAKAKIS et al. (2017) *Understanding the Mirai Botnet*, USENIX Security |
| **Fotos** | Wikimedia Commons: Acabashi, 9yz, Shixart1985, W. Hook, bdk, Retired electrician, 277volts, Qviri, Orderinchaos, Ubahnverleih, Laserlicht, Dante Laurini Jr, MTur Destinos · licenças CC0, CC BY, CC BY-SA ou domínio público |
