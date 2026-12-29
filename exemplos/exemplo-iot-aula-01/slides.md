---
titulo: "Aplicações de Cloud, IoT e Indústria 4.0 — Aula 01"
subtitulo: "Unidade 1 · Elementos e aplicações de IoT"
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

![Carro autônomo com lidar no teto](foto-carro-lidar.jpg)

# Aplicações de Cloud, IoT e Indústria 4.0

### Aula 1 — Elementos, arquitetura e aplicações de IoT

**ARA0058** · Unidade 1 · Tópico 1.1

Caso da aula: a Alfa Serviços e o Edifício Tocantins · Prof. MSc. João Lucas Oliveira · 19:15–21:00

<small class="credit">Foto: 9yz · CC BY 4.0 · Wikimedia Commons</small>

<!-- notes -->
**19:15–19:18 (3 min)** Boas-vindas e combinados do semestre. A aula segue o plano oficial: situação-problema, exposição, debate mediado e Kahoot. Sem intervalo, com duas pausas ativas de 2 minutos (20:00 e 20:26). Anuncie o fio condutor: hoje acompanhamos um caso, o de um prédio comercial cujo ar-condicionado para e ninguém percebe, e ao final a equipe de vocês desenha o serviço que teria evitado o problema. A mesma Alfa volta nas Aulas 2 e 3.
<!-- /notes -->

---

<!-- widget: quote -->

> Quantos objetos conectados à internet existem agora, perto de você?
>
> Conte e anote: voltamos a esse número no fim da aula.

<!-- notes -->
**19:18–19:20 (2 min)** Dinâmica rápida, antes de qualquer slide técnico. Peça para contarem relógio, TV, roteador, lâmpada, caixa de som, carro, câmera, geladeira, catraca. Anote o maior número na lousa e deixe a turma perceber que o número é maior do que imaginavam. Esta pergunta será respondida com dados no slide 14 e retomada no fechamento.
<!-- /notes -->

---

<!-- widget: hero -->

![Câmera IP de segurança presa a um poste](foto-camera-ip.jpg)

#### 31 de outubro de 2025

## Câmeras, gravadores e roteadores comuns, juntos, geraram 29,7 Tbps e bateram o recorde de ataque da internet

A Cloudflare lista roteadores, câmeras IP, gravadores de vídeo e firewalls entre os aparelhos infectados [S1].

<small class="credit">Foto: Acabashi · CC BY-SA 4.0 · Wikimedia Commons · Fonte: [S1] Cloudflare (10/12/2025)</small>

<!-- notes -->
**19:20–19:22 (2 min)** Gancho com notícia recente. Pergunte: "Quem tem uma câmera ou um roteador em casa?" Deixe o silêncio trabalhar e revele: o ataque veio de aparelhos como os de vocês, e não de supercomputadores. A Cloudflare mitigou o ataque sozinha, de forma automática. Cuidado com a precisão: ela diz que os hosts infectados incluem roteadores, câmeras, DVRs, firewalls e máquinas de nuvem, e não que a maioria estava em casas.
<!-- /notes -->

---

<!-- widget: stats cols=3 kicker="O ataque Aisuru (2025)" -->

## O recorde de ataque cresceu quase 7 vezes em um ano, com aparelhos comuns

O Aisuru reúne roteadores, gravadores de vídeo e câmeras conectadas [S1]. O Mirai, em 2016, já mostrava o risco: entrava testando 62 senhas de fábrica [S2].

- **29,7**
  Tbps no pico de 31/10/2025
- **4,2**
  Tbps no recorde de out/2024
- **≈ 500 mil**
  aparelhos infectados, número que dobrou em 4 semanas

<small class="credit">Fontes: [S1] Cloudflare, Aisuru botnet (2025) · [S2] ANTONAKAKIS et al. (2017), Mirai</small>

<!-- notes -->
**19:22–19:24 (2 min)** O ponto não é o número: é a banalidade. De 4,2 para 29,7 Tbps é um aumento de cerca de 707% em um ano, segundo a própria Cloudflare. Plante a pergunta que a aula responde: do que é feita uma "coisa" conectada e como ela chega a esse ponto? Ressalve que são medições da Cloudflare, uma empresa que vende proteção, e que a análise era preliminar. Segurança volta com profundidade na Unidade 4.
<!-- /notes -->

---

<!-- widget: visual origem="ficticio" kicker="Cenário · A cena" -->

## Quinta-feira, 14h12: o chiller do Edifício Tocantins desarma e a Alfa só descobre por telefone

![Prédio de 12 andares com o chiller no topo e a linha do tempo da falha, das 14:12 às 17:20](diag-cena-edificio.svg)

A Alfa mantém o prédio há anos, mas não enxerga nenhum equipamento: quem avisa é o inquilino.

<small class="credit">Fonte: cenário fictício do plano de aula ARA0058 · horários e prédio ilustrativos</small>

<!-- notes -->
**19:24–19:28 (4 min)** Conte como uma história, com a turma de olhos no desenho. Imperatriz, 36 graus, 14h12: o chiller, a máquina que gela a água do prédio inteiro, desarma. Ninguém da Alfa vê isso. Às 14h40 os inquilinos ligam para a portaria, o chamado só chega à Alfa às 15h35 e a peça é trocada às 17h20. Foram 3 h 08 min sem ar. Pergunte: quem avisou a Alfa? E se tivesse sido de madrugada? Resposta esperada: ninguém, só no dia seguinte. Todos os dados são fictícios e servem ao raciocínio.
<!-- /notes -->

---

<!-- widget: visual origem="ficticio" kicker="Cenário · Como a Alfa opera hoje" -->

## Hoje o inquilino é o sensor; com IoT, o próprio equipamento avisa antes da falha

![Duas linhas: hoje, falha, percepção, aviso, visita e conserto; com IoT, sentir, comunicar, decidir, alertar e agir](diag-hoje-vs-iot.svg)

A diferença não é uma máquina nova: é quem detecta o problema e quando.

<small class="credit">Fonte: [S8] DOE/FEMP, O&M Best Practices Guide (2010), manutenção reativa e preditiva</small>

<!-- notes -->
**19:28–19:32 (4 min)** Compare as duas linhas da esquerda para a direita. Em cima, o problema é descoberto por quem sofre. Embaixo, o sensor de vibração e temperatura do compressor percebe a tendência dias antes, e a troca acontece em uma janela combinada. Pergunte: qual etapa da linha de baixo seria impossível sem um objeto conectado? Resposta esperada: sentir e comunicar, que são justamente o que a IoT acrescenta. Antecipe que a aula vai explicar cada uma dessas cinco etapas.
<!-- /notes -->

---

<!-- widget: cards cols=3 kicker="Por que prédios importam" -->

## Prédios consomem 30% da energia do mundo, e a manutenção preditiva custa menos

- ![IEA](marca-iea.svg){: .marca}

    **30 % da energia final**

    Edifícios usam cerca de 30% da energia final e metade da eletricidade do mundo [S7].

- ![DOE](marca-doe.svg){: .marca}

    **8 a 12 % mais barata**

    A manutenção preditiva custa 8 a 12% menos que a preventiva, por agir só quando a máquina precisa [S8].

- ![DOE](marca-doe.svg){: .marca}

    **30 a 40 % mais barata**

    Contra a manutenção reativa, que só age depois da falha, a economia pode passar de 30% [S8].

<small class="credit">Fontes: [S7] IEA, Special Report on Buildings Efficiency (2026) · [S8] DOE/FEMP, O&M Best Practices Guide, Release 3.0 (2010)</small>

<!-- notes -->
**19:32–19:35 (3 min)** Mostre que o problema da Alfa não é só dela: edifícios são grandes consumidores e a forma de manter as máquinas muda o custo. Os números do DOE são estimativas de um guia de 2010 para instalações do governo dos EUA, e variam conforme o quanto a instalação depende de conserto reativo: não prometa esse percentual ao cliente. Pergunte: por que a manutenção preditiva depende de dados? Porque decide pela condição medida da máquina, e não pelo calendário. É esse dado que o sensor fornece.
<!-- /notes -->

---

<!-- widget: ficha origem="ficticio" kicker="Cenário · Situação-problema" -->

## A Alfa Serviços quer vender IoT, mas ainda não sabe quais serviços oferecer

- **120** prédios com contrato de manutenção
- **600** funcionários, com equipe própria de software
- **6** desenvolvedores disponíveis para o primeiro piloto

### O que a diretoria vê

- Concorrentes vendendo "prédio inteligente"
- Clientes que só ligam depois que algo quebra
- Nenhuma ideia de por onde começar

### O que ela precisa decidir

1. **Escolher** serviços que caibam em um desenho simples
2. **Separar** o que fica perto do sensor e o que vai à nuvem
3. **Avaliar** limites de custo, energia e segurança

> **Que serviços IoT a Alfa poderia oferecer e quais as limitações de cada um?**

<small class="credit">Fonte: plano de aula ARA0058 · empresa e números fictícios</small>

<!-- notes -->
**19:35–19:39 (4 min)** Apresente o cenário e deixe a pergunta aberta. Colha 3 ideias de serviço em 2 minutos (energia, climatização, acesso, manutenção preditiva, elevadores). Não corrija agora: ao longo da aula cada ideia será testada contra o ciclo, os 6 blocos e as 3 camadas, e a equipe volta a ela na atividade das 20:34. Aponte as restrições: seis desenvolvedores e orçamento limitado obrigam a escolher poucos serviços. A Alfa volta na Aula 2, quando comprar outra empresa, e na Aula 3, com três filiais.
<!-- /notes -->

---

<!-- widget: agenda kicker="O roteiro de hoje" -->

## Quatro blocos, do conceito de IoT até a análise do caso da Alfa

1. **19:41** O que é uma “coisa” conectada, de onde veio e onde trabalha
2. **20:02** Anatomia: seis blocos, o dispositivo e as três camadas
3. **20:28** Decisão de arquitetura: borda ou nuvem?
4. **20:34** Análise do caso em equipe, Kahoot e grupos do semestre

<!-- notes -->
**19:39–19:41 (2 min)** Objetivos do plano oficial: analisar os elementos de uma arquitetura IoT, examinar cada elemento e identificar aplicações. Leitura: SANTOS et al. (SBC, 2016), p. 1-7. Escopo de hoje: o que é e como se organiza um sistema IoT. Fica para depois: protocolos e padronização (Aula 2), plataformas e arquiteturas de referência (Aula 3), programação da borda em Python (Unidade 3) e indústria 4.0 (Unidade 4). Diga o que cai na prova: o ciclo, os seis blocos, as três camadas e o raciocínio borda versus nuvem.
<!-- /notes -->

---

<!-- widget: visual kicker="Bloco 1 · Ciclo da IoT" -->

## IoT é um ciclo: sentir, comunicar, decidir e agir, sem parar

![Ciclo IoT em quatro etapas, com o exemplo da sala de servidores a 31,8 °C](diag-ciclo-iot.svg)

No Edifício Tocantins: o termistor mede, a rede leva, a regra decide e o ar reserva age [S4].

<small class="credit">Fonte: [S4] SANTOS et al. (2016)</small>

<!-- notes -->
**19:41–19:45 (4 min)** Defina IoT sem jargão: objetos físicos que medem, conversam pela rede e agem. Percorra as quatro etapas com o exemplo da sala de servidores do prédio: o termistor lê 31,8 °C, o Wi-Fi e o MQTT levam o dado, a regra "acima de 30 °C é alerta" decide e o relé liga o ar reserva e avisa o técnico. Mostre que o ciclo nunca para: o sensor mede de novo após a ação. Pergunte: o que mudaria no caso das 14h12 se esse ciclo já existisse? Resposta esperada: o alerta viria antes do desarme.
<!-- /notes -->

---

<!-- widget: default kicker="Verificação · Votação rápida" -->

## Qual etapa compara os 31,8 °C medidos com o limite de 30 °C?

Pense na sala de servidores do Edifício Tocantins. Vote em 30 segundos e explique à dupla.

- **A)** Sentir
- **B)** Comunicar
- **C)** Decidir
- **D)** Agir

<!-- notes -->
**19:45–19:47 (2 min)** Gabarito: **C**. A) está errada porque sentir só mede e entrega o número, sem compará-lo com nada. B) confunde levar o dado com avaliar o dado: a rede transporta, não decide. D) é o erro mais tentador, porque o alerta e o ar reserva parecem "a decisão", mas são a ação que vem depois de a regra decidir. Peça a quem acertou que explique a quem errou. Se muitos escolherem D, volte ao slide do ciclo e aponte a seta entre as etapas 3 e 4.
<!-- /notes -->

---

<!-- widget: timeline cols=5 kicker="Bloco 1 · História" -->

## A ideia tem 25 anos, mas só decolou quando sensores e nuvem ficaram baratos

1. **1999**
   *Kevin Ashton* usa a expressão “Internet of Things” ao propor etiquetas RFID na cadeia de suprimentos [S5]
2. **2008**
   *Mais coisas que pessoas.* Segundo a Cisco, os objetos conectados passam o número de habitantes [S6]
3. **2015**
   *Nuvem entra no jogo.* AWS IoT e Azure IoT Suite oferecem plataformas gerenciadas
4. **2016**
   *Mirai.* O primeiro grande ataque feito por dispositivos IoT mostra o custo de ignorar segurança [S2]
5. **2025**
   *Aisuru.* O recorde sobe para 29,7 Tbps e a IoT chega a 21 bilhões de conexões [S1][S3]

<small class="credit">Fontes: [S5] ASHTON (2009) · [S6] Cisco IBSG (2011) · [S2] ANTONAKAKIS (2017) · [S1] Cloudflare (2025) · [S3] IoT Analytics (2026)</small>

<!-- notes -->
**19:47–19:50 (3 min)** Conte como uma história: RFID, smartphone barato, nuvem pública, incidente, escala. A cada marco, pergunte "o que ficou barato aqui?". Detalhe de precisão: Ashton disse que a expressão surgiu em uma apresentação na Procter & Gamble em 1999, relatada no artigo de 2009; e a Cisco estima que a IoT "nasceu" entre 2008 e 2009, quando havia mais coisas conectadas do que pessoas. Não peça decoreba de datas: peça a ideia de que o custo do sensor e da nuvem abriu o mercado.
<!-- /notes -->

---

<!-- widget: cards cols=4 kicker="Bloco 1 · Mercado" -->

## A nuvem de IoT tem donos, e as plataformas também mudam

- ![AWS](marca-aws.svg){: .marca}

    **AWS IoT Core**

    Serviço da Amazon para conectar e gerenciar dispositivos.

- ![Microsoft Azure](marca-azure.svg){: .marca}

    **Azure IoT Hub**

    Serviço equivalente da Microsoft, integrado ao restante do Azure.

- ![Google Cloud](marca-google-cloud.svg){: .marca}

    **Google Cloud IoT Core**

    Foi encerrado em 16/8/2023. Plataforma não dura para sempre [S14].

- ![Cloudflare](marca-cloudflare.svg){: .marca}

    **Cloudflare**

    Mitigou mais de 3 300 ataques hipervolumétricos do Aisuru em 2025 [S1].

<small class="credit">Fontes: [S14] Google Cloud (2023) · [S15] documentação da AWS e da Microsoft · [S1] Cloudflare (2025)</small>

<!-- notes -->
**19:50–19:52 (2 min)** Quem vende o quê. Na Aula 3 comparamos plataformas; hoje o recado é que a escolha de plataforma é uma decisão de longo prazo, e a Alfa precisará considerá-la. Pergunte: o que acontece com 4 000 sensores se a plataforma é descontinuada? Resposta esperada: continuam instalados, mas sem serviço, e cada um precisa ser reconfigurado. O número da Cloudflare é de ataques classificados como hipervolumétricos, e não do total de ataques que ela bloqueou.
<!-- /notes -->

---

<!-- widget: stats cols=3 kicker="Bloco 1 · A escala" -->

## Já existem mais de duas conexões IoT para cada pessoa no planeta

São cerca de 8 bilhões de pessoas e 21 bilhões de conexões IoT ativas [S3]. A previsão é chegar a 37,9 bilhões em 2030. A conta exclui celulares e computadores.

- **21,0 bi**
  conexões IoT ativas em 2025
- **23,8 bi**
  previstas até o fim de 2026
- **37,9 bi**
  previstas para 2030

<small class="credit">Fonte: [S3] IoT Analytics, State of IoT 2026 (09/12/2026)</small>

<!-- notes -->
**19:52–19:54 (2 min)** Compare com o número da turma, anotado no começo da aula. Cada "coisa" é uma superfície de ataque e também uma oportunidade de emprego e de serviço para a Alfa. Explique o critério da fonte: a IoT Analytics conta dispositivos ativos e gateways, e não cada sensor; exclui celulares, computadores e etiquetas RFID simples. Por isso o número de sensores reais é ainda maior. Pergunte: o número de vocês ficou perto ou longe de 2,6 conexões por pessoa (21 bi ÷ 8 bi)?
<!-- /notes -->

---

<!-- widget: cards cols=4 kicker="Bloco 1 · Onde trabalha (1/2)" -->

## IoT já está no seu dia a dia, em casa, no pulso, na rua e no campo

- ![Casa inteligente](foto-casa.jpg)

    **Smart Home**

    Termostatos e luzes que aprendem a rotina e cortam consumo.

- ![Relógio inteligente](foto-relogio.jpg)

    **Wearables**

    Pulso e oxigenação medidos o dia todo, com alerta de arritmia.

- ![Carro com lidar](foto-carro-lidar.jpg)

    **Smart Cars**

    Lidar, câmeras e telemetria: o carro enxerga e conversa com a via.

- ![Trator no campo](foto-fazenda.jpg)

    **Smart Farming**

    Sensores no trator e no solo ajustam adubo e irrigação metro a metro.

<small class="credit">Fonte: [S4] SANTOS et al. (2016) · fotos: Wikimedia Commons, autores no último slide</small>

<!-- notes -->
**19:54–19:57 (3 min)** Peça a cada vertical um exemplo real que o aluno já usou. Smart Farming conecta com a economia da região. Pergunte qual dessas verticais a Alfa poderia atender: o Edifício Tocantins combina Smart Home em escala (clima e luz de 38 salas) com Smart Grids (medição de energia). O que une todos os casos é o mesmo ciclo: medir, comunicar, decidir e agir. Avise que as oito verticais, nesta e na próxima tela, serão as opções de serviço na atividade final.
<!-- /notes -->

---

<!-- widget: cards cols=4 kicker="Bloco 1 · Onde trabalha (2/2)" -->

## ...e também sustenta a infraestrutura invisível: loja, rede elétrica, cidade e hospital

- ![Etiqueta eletrônica de preço](foto-varejo-etiqueta.jpg)

    **Smart Retail**

    Etiquetas eletrônicas e RFID mantêm preço e estoque sempre certos.

- ![Medidor de energia na rede](foto-rede-medidor.jpg)

    **Smart Grids**

    Medidores inteligentes leem o consumo à distância e localizam perdas.

- ![Radar na cidade](foto-smart-city-radar.jpg)

    **Smart Cities**

    Radares e sensores ajustam semáforos conforme o fluxo real.

- ![Bomba de infusão](foto-saude-bomba.jpg)

    **Healthcare**

    Bombas de infusão conectadas registram cada dose administrada.

<small class="credit">Fonte: [S4] SANTOS et al. (2016) · fotos: Wikimedia Commons, autores no último slide</small>

<!-- notes -->
**19:57–20:00 (3 min)** Essas oito verticais serão as opções de serviço da atividade final. Peça para já irem pensando em qual chamou atenção e em qual a Alfa conseguiria atender com 6 desenvolvedores. Observe que três dessas verticais (rede elétrica, cidade e hospital) são infraestrutura crítica, onde uma falha tem custo alto. **20:00–20:02 · Pausa ativa (2 min).** Todos de pé: alongar e, em duplas, citar um dispositivo IoT que usaram hoje antes de chegar à aula.
<!-- /notes -->

---

<!-- widget: visual kicker="Bloco 2 · Seis blocos" -->

## Todo sistema IoT, de um relógio a uma plataforma de petróleo, usa os mesmos 6 blocos

![Seis blocos de um sistema IoT com o exemplo do prédio: identificação, sensoriamento e atuação, comunicação, computação, serviços e semântica](diag-6-blocos.svg)

Os blocos descrevem o que todo objeto conectado precisa ter, não como ele é construído [S4].

<small class="credit">Fonte: [S4] SANTOS et al. (2016), referência SBC</small>

<!-- notes -->
**20:02–20:07 (5 min)** Mapeie o sensor da sala de servidores nos 6 blocos, um por um: quem identifica? Um nome único, SALA8-T01. Quem mede e age? O termistor e o relé do ar reserva. Quem comunica? Wi-Fi e MQTT. Quem computa? O ESP32, aplicando a regra. Quem transforma em serviço? O painel e o alerta ao técnico. E quem dá significado? É a semântica: saber que 27,4 °C, naquele sensor, é a sala de servidores. Isso fixa o vocabulário da disciplina; os blocos voltam na atividade final.
<!-- /notes -->

---

<!-- widget: visual kicker="Bloco 2 · O dispositivo" -->

## Um dispositivo IoT é um minicomputador com cinco partes: sensor, cérebro, rádio, atuador e energia

![Diagrama de blocos de um dispositivo IoT: sensor, ESP32, rádio, atuador e energia](diag-anatomia-dispositivo.svg)

A bateria dimensiona tudo: quanto mais o rádio transmite, menos o dispositivo dura [S13].

<small class="credit">Fonte: [S13] STEVAN JR. (2015)</small>

<!-- notes -->
**20:07–20:11 (4 min)** Siga o caminho: grandeza física, ADC (que converte a tensão em número), ESP32, rádio. O atuador fecha o ciclo, ligando o relé do ar reserva. Energia é o limite: projete para dormir e acordar só quando necessário. Pergunte: por que o sensor da sala de servidores pode ficar na tomada, mas o de um estacionamento externo provavelmente precisa de bateria? Resposta esperada: onde há fonte, a energia deixa de limitar a frequência de envio; sem fonte, cada transmissão custa vida útil.
<!-- /notes -->

---

<!-- widget: cards cols=2 kicker="Bloco 2 · O cérebro" -->

## O ESP32 é um cérebro barato que traz Wi-Fi, Bluetooth e dezenas de pinos

- ![Placa ESP32](foto-esp32.jpg)

    **A placa**

    Wi-Fi e Bluetooth LE integrados, sem módulo extra, e dezenas de pinos GPIO para sensores e atuadores.

- ![Espressif](marca-espressif.svg){: .marca}

    **A fabricante: Espressif**

    CPU de dois núcleos a 240 MHz, 520 KB de RAM e consumo de 10 µA em deep sleep [S9]. Na Unidade 3 programamos placas como esta em Python. No Edifício Tocantins, ele seria o cérebro do sensor SALA8-T01.

<small class="credit">Foto: Ubahnverleih · CC0 · Wikimedia Commons · Fonte: [S9] Espressif, ESP32 Series Datasheet</small>

<!-- notes -->
**20:11–20:13 (2 min)** Se tiver uma placa, passe pela sala. Reforce: a Unidade 3 trata de Arduino, NodeMCU e Raspberry Pi com Python. Para a Alfa, o ESP32 é o tipo de sensor barato que dá escala: com 6 desenvolvedores, o custo por unidade e a facilidade de programação pesam tanto quanto a potência. Os valores de CPU, RAM e deep sleep vêm do datasheet da Espressif; o consumo real depende da placa, do regulador e do sensor ligado.
<!-- /notes -->

---

<!-- widget: visual kicker="Bloco 2 · Arquitetura" -->

## Os dados sobem por três camadas: borda, rede e nuvem

![Arquitetura IoT em três camadas: borda, rede e nuvem, com o exemplo do Edifício Tocantins](diag-3-camadas.svg)

Esqueleto de todas as aulas do semestre: adaptação didática das camadas de SANTOS et al. [S4]; a ISO/IEC 30141 detalha a ideia [S10].

<small class="credit">Fontes: [S4] SANTOS et al. (2016) · [S10] ISO/IEC 30141:2018</small>

<!-- notes -->
**20:13–20:16 (3 min)** Este é o slide-âncora do semestre. Cada aula futura se encaixa em uma camada: protocolos e plataformas (Aulas 2 e 3), borda em Python (Unidade 3), indústria (Unidade 4) e nuvem (Unidade 5). Percorra o exemplo do prédio: o gateway do 8º andar decide o alarme; o MQTT leva o dado; a nuvem guarda e compara os 120 prédios. Esclareça: borda, rede e nuvem é uma simplificação didática; a norma ISO/IEC 30141 usa outro vocabulário (domínios), que veremos na Aula 3.
<!-- /notes -->

---

<!-- widget: visual kicker="Bloco 2 · O protocolo MQTT" -->

## O sensor publica em um tópico e quem precisa do dado assina, sem conhecer o sensor

![Sensor SALA8-T01 publica 31,8 °C no tópico predio/sala8/temp; o broker MQTT entrega ao painel, à regra de alerta e ao banco de histórico](diag-mqtt.svg)

MQTT é um protocolo leve de publicar e assinar, feito para aparelhos pequenos e redes lentas [S12].

<small class="credit">Fonte: [S12] OASIS, MQTT Version 3.1.1 (2014)</small>

<!-- notes -->
**20:16–20:18 (2 min)** Use o desenho para dar nome ao que apareceu na camada de rede. O sensor SALA8-T01 publica 31,8 °C no tópico predio/sala8/temp; o broker é o carteiro que entrega a mensagem a todos que assinaram esse tópico: o painel, a regra de alerta e o banco de histórico. Pergunte: o que a Alfa ganha por o sensor não conhecer quem lê o dado? Resposta esperada: pode acrescentar um novo serviço sem tocar nos 4 800 aparelhos já instalados. O protocolo é detalhado na Aula 2 e na Unidade 2.
<!-- /notes -->

---

<!-- widget: flow cols=5 origem="ficticio" kicker="Bloco 2 · Exemplo resolvido · A jornada de um dado" -->

## Acompanhe uma leitura de 27,4 °C do sensor da sala 8 até o painel da Alfa

Cada etapa é um ponto onde o dado pode se perder, e por isso é um ponto onde se projeta.

1. **Medir**  
   O termistor muda a tensão; o ADC vira número.
2. **Empacotar**  
   O ESP32 monta o pacote JSON `{"t": 27.4}` de cerca de 200 bytes.
3. **Publicar**  
   MQTT envia ao tópico `predio/sala8/temp`.
4. **Guardar**  
   O broker entrega e o banco grava a série temporal.
5. **Mostrar**  
   O painel exibe 27,4 °C; se passar de 30 °C, a regra dispara o alerta.

<small class="credit">Fontes: [S11] KUROSE; ROSS (2013) · [S12] OASIS (2014), MQTT</small>

<!-- notes -->
**20:18–20:22 (4 min)** Faça a turma "ser o pacote": cada aluno de uma fileira é uma etapa. Pergunte onde o dado pode se perder: o Wi-Fi caiu, o broker ficou fora, o banco encheu. Cada ponto de perda é uma decisão de projeto: guardar a leitura no dispositivo até a rede voltar, por exemplo. Este exemplo será retomado na Aula 3, com a mesma leitura de 27,4 °C atravessando as camadas da ITU-T. MQTT é detalhado na Unidade 2 e na Aula 2.
<!-- /notes -->

---

<!-- widget: blocos cols=3 kicker="Bloco 2 · Erro comum" -->

## Conectar o sensor à internet sem trocar a senha de fábrica transforma o prédio em arma

O ataque de 2016 não usou falha sofisticada: bastou o aparelho ligado à rede com a senha de fábrica [S2].

> **Erro comum**
>
> Instalar o aparelho, ligá-lo à rede e deixar a senha de fábrica, como admin/admin.
{: .erro}

> **Exemplo: o Mirai**
>
> Testava 62 senhas de fábrica e chegou a mais de 600 mil dispositivos infectados [S2].
{: .ex}

> **O que a Alfa deve fazer**
>
> Senha única por aparelho, rede separada dos inquilinos e atualização remota.
{: .def}

<small class="credit">Fontes: [S2] ANTONAKAKIS et al. (2017) · [S1] Cloudflare (2025)</small>

<!-- notes -->
**20:22–20:24 (2 min)** Pergunte primeiro: se a câmera do hall do prédio funciona, a Alfa corre algum risco? A maioria dirá que não. Então mostre que o Mirai não usou falha sofisticada: bastou testar uma lista curta de senhas de fábrica em aparelhos expostos, e a Aisuru de 2025 repete a lógica em escala maior. A Alfa responde pelos aparelhos que instala em 120 prédios; uma câmera com senha padrão vira ponto de entrada para a rede do inquilino. Segurança aprofunda na Unidade 4.
<!-- /notes -->

---

<!-- widget: default kicker="Verificação · Votação rápida" -->

## Qual bloco garante que 27,4 °C, naquele sensor, significa a sala de servidores?

Considere o sistema do Edifício Tocantins. Vote em 30 segundos e discuta com a dupla.

- **A)** Identificação
- **B)** Comunicação
- **C)** Semântica
- **D)** Serviços

<!-- notes -->
**20:24–20:26 (2 min)** Gabarito: **C**. A) está errada porque identificação só dá o nome único ao sensor, SALA8-T01, sem dizer o que o valor quer dizer. B) confunde transportar com interpretar: o Wi-Fi leva 27,4 sem saber o que é. D) é o mais tentador, porque o painel mostra o valor, mas quem diz que aquele número é a temperatura da sala é a semântica, o significado combinado entre sistemas. Se muitos errarem, volte ao slide dos seis blocos. **20:26–20:28 · Pausa ativa (2 min).** Em pé, cada fileira encena uma etapa da jornada do dado.
<!-- /notes -->

---

<!-- widget: compare kicker="Bloco 3 · Onde decidir" -->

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

<small class="credit">Fontes: [S4] SANTOS et al. (2016) · [S10] ISO/IEC 30141:2018</small>

<!-- notes -->
**20:28–20:31 (3 min)** Regra prática: decisões urgentes e filtros na borda; histórico, comparação e IA na nuvem. Pergunta: no Edifício Tocantins, o alarme de 30 °C da sala de servidores deve ser decidido onde? Resposta esperada: na borda, no gateway do andar, porque precisa funcionar mesmo que a internet caia. E a comparação do consumo dos 120 prédios? Na nuvem, porque exige o conjunto. Mostre que não é "um ou outro": a boa arquitetura decide cada coisa onde ela custa menos.
<!-- /notes -->

---

<!-- widget: visual origem="ficticio" kicker="Bloco 3 · Filtrar na borda" -->

## Só os eventos sobem à nuvem, e o vídeo inteiro fica no gateway do prédio

![Câmera do hall envia 43 GB por dia ao gateway; o gateway detecta eventos e envia 0,3 MB por dia à nuvem](diag-funil-dados.svg)

O gateway funciona como um filtro: a decisão e a economia de tráfego acontecem antes da internet.

<small class="credit">Fonte: cálculo do professor (hipótese ilustrativa, não medição)</small>

<!-- notes -->
**20:31–20:32 (1 min)** Mostre o caminho da esquerda para a direita antes de dar os números: a câmera produz vídeo contínuo, o gateway da borda decide o que é evento e só isso segue para a nuvem. A faixa grossa e o fio fino dão a ideia de proporção sem precisar de conta. No próximo slide a conta é feita passo a passo. Pergunte: o que a Alfa perde se mandar só os eventos? Resposta esperada: o vídeo bruto, que talvez precise ser guardado localmente por prazo curto.
<!-- /notes -->

---

<!-- widget: stats cols=3 origem="ficticio" kicker="Bloco 3 · Exemplo resolvido" -->

## Filtrar na borda: de 43 GB por dia para menos de 1 MB

Uma câmera 1080p do hall a 4 Mbps enviando vídeo contínuo, contra um evento JSON de 200 bytes por minuto.

- **43 GB**
  por dia enviando todo o vídeo para a nuvem
- **0,3 MB**
  por dia enviando só os eventos detectados
- **−99,99 %**
  de tráfego e de custo de transmissão

<small class="credit">Fonte: cálculo do professor (hipótese ilustrativa, não medição)</small>

<!-- notes -->
**20:32–20:34 (2 min)** Mostre a conta passo a passo: 4 Mbps × 86 400 s = 345 600 Mb, que dividido por 8 dá cerca de 43 GB; e 200 B × 1 440 min = 288 000 B, cerca de 0,3 MB. A redução é de mais de 99,99%. Este é o método que a atividade vai pedir no Nível 2, com os dados do Edifício Tocantins. Ressalve que são valores ilustrativos: câmeras reais usam compressão e taxas diferentes, e a borda precisa de um processador capaz de detectar o evento.
<!-- /notes -->

---

<!-- widget: activity origem="ficticio" kicker="Cenário · Análise em grupo · 15 min" -->

## Em 15 minutos sua equipe desenha o primeiro serviço IoT da Alfa para o Edifício Tocantins

1. **Nível 1 · guiado · 4 min**
   Complete os 6 blocos do sensor da sala 8: faltam comunicação, computação e semântica.
2. **Nível 2 · adaptado · 4 min**
   Calcule os MB por dia enviados à nuvem: 4 800 sensores × 200 B × 1 440 leituras.
3. **Nível 3 · autônomo · 5 min**
   Escolha uma das 8 verticais, decida o que fica na borda, justifique e aponte a maior limitação.

> **Pré-requisitos**
>
> Slides 10, 17, 20, 25 e 27.
>
> **Dados**
>
> 120 prédios · 40 sensores por prédio · 1 leitura por minuto · 200 B por leitura.
>
> **Critérios**
>
> 4 + 3 + 3 pontos (total 10).
>
> **Entrega**
>
> 1 folha: equipe, 6 blocos, volume diário, borda e limitação.

<!-- notes -->
**20:34–20:49 (15 min)** Formem equipes de 4 a 5 pessoas nos 2 primeiros minutos e circulem entre as bancadas. **Gabarito:** Nível 1: comunicação = Wi-Fi e MQTT; computação = ESP32 aplicando a regra de 30 °C; semântica = 27,4 °C no sensor SALA8-T01 significa a temperatura da sala de servidores. Nível 2: 120 × 40 = 4 800 sensores; 4 800 × 200 B = 960 000 B por minuto; × 1 440 = 1 382 400 000 B, cerca de 1 382,4 MB, ou 1,38 GB por dia. Nível 3 (resposta esperada): decidir o alarme na borda e levar à nuvem só o histórico e a comparação entre prédios; limitações aceitas: custo do sensor, energia, segurança, privacidade e dependência da plataforma. Erros esperados: esquecer um zero no volume, confundir bits com bytes e escolher um serviço sem dizer o que fica na borda.
<!-- /notes -->

---

<!-- widget: blocos cols=3 origem="ficticio" kicker="Debriefing · Resposta esperada" -->

## Resposta esperada: três lacunas preenchidas, 1,38 GB por dia e o alarme decidido na borda

Compare a resposta da sua equipe com este gabarito e corrija a sua ficha antes de entregar.

> **Nível 1 · Os 3 blocos**
>
> Comunicação: Wi-Fi e MQTT. Computação: ESP32 com a regra. Semântica: 27,4 °C é a sala de servidores.
{: .def}

> **Nível 2 · O volume**
>
> 4 800 sensores × 200 B × 1 440 = 1 382,4 MB por dia, cerca de 1,38 GB.
{: .ex}

> **Nível 3 · A decisão**
>
> Alarme na borda, histórico e comparação na nuvem. Limitação: segurança e custo dos sensores.
{: .atencao}

<small class="credit">Fonte: cálculo didático do professor com os dados do slide da atividade</small>

<!-- notes -->
**20:49–20:51 (2 min)** Peça a dois grupos que mostrem a conta do Nível 2 no quadro e a um terceiro que defenda o Nível 3. Erros comuns: esquecer que 4 800 sensores é 120 vezes 40, trocar 200 B por 200 bits, e escolher a nuvem para o alarme sem discutir o que acontece se a internet cair. Várias respostas do Nível 3 podem estar certas se disserem o que fica na borda e por quê. Pergunte: qual limitação pesaria mais para a Alfa com 6 desenvolvedores? Em geral, segurança e manutenção dos aparelhos instalados.
<!-- /notes -->

---

<!-- widget: visual origem="ficticio" kicker="Debriefing · Mapa de serviços" -->

## Cada serviço da Alfa pede uma decisão diferente sobre onde processar e o que limitar

![Tabela de quatro serviços da Alfa: climatização, energia, acesso e elevadores, com o que medem, onde decidem e a maior limitação](diag-mapa-servicos.svg)

Esta é a resposta à pergunta da ficha: serviços possíveis e a limitação que pesa em cada um.

<small class="credit">Fonte: síntese do professor com [S1] Cloudflare (2025), [S2] ANTONAKAKIS et al. (2017) e [S8] DOE/FEMP (2010)</small>

<!-- notes -->
**20:51–20:52 (1 min)** Feche o ciclo da pergunta que abriu a aula: que serviços IoT a Alfa poderia oferecer e quais as limitações de cada um? Percorra as quatro linhas e peça que cada equipe diga qual das suas ideias da atividade cabe em qual linha. Destaque que a coluna da direita muda de serviço para serviço: falso alarme na climatização, privacidade na energia, segurança no acesso, responsabilidade nos elevadores. Os serviços são exemplos do plano de aula, não uma lista fechada.
<!-- /notes -->

---

<!-- widget: cards cols=5 density=big kicker="Verificação · Kahoot" -->

## Cinco perguntas para fechar o Kahoot da semana

1. **Qual bloco?** O que dá nome único ao objeto na rede.
2. **Borda ou nuvem?** Onde decidir o alarme de 30 °C da sala de servidores.
3. **Qual a ordem?** O ciclo da IoT, da primeira à última etapa.
4. **O que o Mirai explorou?** A fraqueza usada para invadir câmeras.
5. **Quantas camadas?** Quantas tem a arquitetura-base vista hoje.

<small class="credit">Fonte: questões no estilo da Atividade Autônoma Aura · ARA0058, semana 1</small>

<!-- notes -->
**20:52–20:56 (4 min)** Rode o Kahoot com estas perguntas (4 opções cada). Gabarito: 1 identificação; 2 borda, no gateway do andar; 3 sentir, comunicar, decidir e agir; 4 senhas de fábrica; 5 três (borda, rede e nuvem). Para cada pergunta, peça a quem errou que diga qual distrator escolheu e por quê. Se a turma errar a pergunta 2, volte ao slide da borda e da nuvem e à conta de 43 GB. Peça como ticket de saída: uma frase sobre o que mais mudou na sua ideia de IoT hoje.
<!-- /notes -->

---

<!-- widget: stats cols=3 kicker="Fechamento" -->

## Voltando ao número da lousa e ao prédio: o que a Alfa leva desta aula

O caso do chiller cabe em um só desenho: seis blocos, três camadas e uma decisão sobre onde processar. Com sensores, o alerta viria antes da falha, e não 83 minutos depois.

- **Ciclo**
  Sentir, comunicar, decidir e agir, em três camadas e seis blocos
- **Escolha**
  Borda ou nuvem: cada decisão troca latência, custo e autonomia
- **Cuidado**
  Aparelho conectado sem segurança vira arma, como no Mirai e no Aisuru

<small class="credit">Fontes: [S4] SANTOS et al. (2016), p. 1-7 · [S1] Cloudflare (2025) · [S2] ANTONAKAKIS et al. (2017)</small>

<!-- notes -->
**20:56–20:58 (2 min)** Retome o número de objetos contados no início e compare com os 21 bilhões de conexões do mundo. Volte ao Edifício Tocantins: entre o desarme às 14h12 e o chamado às 15h35 passaram 83 minutos que um sensor teria evitado. Peça para cada equipe guardar a ficha: ela vira a primeira versão da arquitetura do projeto do semestre. Recolha os tickets de saída e lembre que a Aula 2 começa com outra empresa comprada pela Alfa.
<!-- /notes -->

---

<!-- widget: cover -->

![UniFacimp Wyden](logo.svg){: .logo}

![Raspberry Pi usado como gateway](foto-raspberrypi.jpg)

# Próxima aula

### Aula 2 — Padronização e protocolos de conectividade

Situação-problema: a Alfa adquiriu outra empresa, com tecnologias distintas, e precisa fazê-las se comunicar.

**Leitura:** SANTOS et al. (2016), p. 7-10 · **Tragam:** notebook com Python 3

<small class="credit">Foto: Laserlicht · CC BY-SA 4.0 · Wikimedia Commons</small>

<!-- notes -->
**20:58–21:00 (2 min)** Despedida e recolhimento das fichas. Anuncie a leitura e peça que tragam o notebook com Python 3 instalado. A Aula 2 mostra que o problema da Alfa não é mais medir, e sim fazer sistemas diferentes conversarem: protocolos, padrões e a pilha de comunicação.
<!-- /notes -->

---

<!-- widget: default density=tight kicker="Referências (1/4)" -->

## Fontes S1 a S4: segurança, mercado e base didática da aula

| Cód. | Fonte e endereço | Sustenta | Limite |
|---|---|---|---|
| **S1** | Cloudflare, *Aisuru botnet* (10/12/2025) · cloudflare.com/threat-intelligence/research/report/aisuru-botnet | 29,7 Tbps em 31/10/2025; ≈ 500 mil hosts; 3 300 ataques | Telemetria própria; análise preliminar |
| **S2** | ANTONAKAKIS et al., *Understanding the Mirai Botnet*, USENIX Security (2017) · usenix.org/system/files/conference/usenixsecurity17/sec17-antonakakis.pdf | 62 senhas de fábrica; mais de 600 mil infectados | Retrato de 2016-2017 |
| **S3** | IoT Analytics, *State of IoT 2026* (09/12/2026) · iot-analytics.com/number-connected-iot-devices | 21,0 bi (2025), 23,8 bi (2026), 37,9 bi (2030) | Previsão; conta dispositivos e gateways |
| **S4** | SANTOS et al., *Internet das Coisas: da Teoria à Prática*, SBRC (2016) · sbrc2016.ufba.br/minicurso/minicurso-1 | Ciclo, seis blocos e camadas | Borda/rede/nuvem é adaptação didática |

<!-- notes -->
**Apoio ao professor (não projetar por muito tempo).** Estas oito fontes sustentam os números e as afirmações dos slides de abertura. Cada linha traz o que a fonte sustenta e onde ela não vale, para que o aluno aprenda a citar com limite. Duas observações: o site da RFID Journal e a página da ISO bloquearam a verificação automática, então confirme o link antes de divulgar; e os dados do cenário do Edifício Tocantins são fictícios, enquanto os números de Cloudflare, IoT Analytics, IEA e DOE são reais e datados.
<!-- /notes -->

---

<!-- widget: default density=tight kicker="Referências (2/4)" -->

## Fontes S5 a S8: origem do termo, história e prédios eficientes

| Cód. | Fonte e endereço | Sustenta | Limite |
|---|---|---|---|
| **S5** | ASHTON, *That “Internet of Things” Thing*, RFID Journal (2009) · rfidjournal.com | Origem da expressão em 1999 | Relato do próprio autor |
| **S6** | EVANS, *The Internet of Things*, Cisco IBSG (2011) · cisco.com/c/dam/en_us/about/ac79/docs/innov/IoT_IBSG_0411FINAL.pdf | IoT “nasceu” entre 2008 e 2009 | Estimativa de 2011 |
| **S7** | IEA, *Special Report on Buildings Efficiency* (2026) · iea.org/reports/special-report-on-buildings-efficiency | 30% da energia final e metade da eletricidade | Média global, não de um prédio |
| **S8** | DOE/FEMP, *O&M Best Practices Guide*, Release 3.0 (2010) · www1.eere.energy.gov/femp/pdfs/om_5.pdf | Preditiva custa 8 a 12% menos que preventiva | Estimativa para instalações dos EUA |

<!-- notes -->
**Apoio ao professor.** Continuação das fontes de abertura. O RFID Journal e a ISO bloquearam a verificação automática: confirme o link antes de divulgar. Cada linha mostra o que a fonte sustenta e onde ela não vale, para o aluno aprender a citar com limite.
<!-- /notes -->

---

<!-- widget: default density=tight kicker="Referências (3/4)" -->

## Fontes S9 a S12: chip, norma, redes e protocolo MQTT

| Cód. | Fonte e endereço | Sustenta | Limite |
|---|---|---|---|
| **S9** | Espressif, *ESP32 Series Datasheet* · espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf | 240 MHz, 520 KB de RAM, 10 µA em deep sleep | Valores do chip, não da placa |
| **S10** | ISO/IEC 30141:2018, *IoT Reference Architecture* · iso.org/standard/65695.html | Modelo de referência de IoT | Norma paga; vocabulário diferente |
| **S11** | KUROSE; ROSS, *Redes de Computadores e a Internet* (2013) | Jornada do dado na rede | Livro genérico de redes |
| **S12** | OASIS, *MQTT Version 3.1.1* (2014) · docs.oasis-open.org/mqtt/mqtt/v3.1.1 | Publicação em tópicos | Versão 5 já existe |

<!-- notes -->
**Apoio ao professor.** Fontes técnicas da parte de arquitetura. A ISO/IEC 30141 é norma paga, então use só o vocabulário. Se uma URL mudar, atualize esta tabela antes da próxima turma e cite sempre o limite de cada fonte ao usar o número em sala, como modelo para os trabalhos dos alunos.
<!-- /notes -->

---

<!-- widget: default density=tight kicker="Referências (4/4)" -->

## Fontes S13 a S15, bibliografia da disciplina e créditos das fotos

| Cód. | Fonte e endereço | Sustenta | Limite |
|---|---|---|---|
| **S13** | STEVAN JR., *Python e Arduino* (2015) | Partes de um dispositivo | Foco em Arduino |
| **S14** | Google Cloud, IoT Core (aposentado em 16/8/2023) · github.com/GoogleCloudPlatform/java-docs-samples/tree/main/iot | Fim do IoT Core | Aviso em repositório oficial |
| **S15** | Documentação AWS IoT Core e Azure IoT Hub · docs.aws.amazon.com/iot · learn.microsoft.com/azure/iot-hub | Papel dos serviços | Preços e limites mudam |

**Básica:** BANIN (2018) *Python 3: Conceitos e Aplicações* · SILVA et al. (2020) *Cloud Computing* · STEVAN JR. (2015) *Python e Arduino*. **Fotos:** Acabashi, 9yz, Ubahnverleih, Laserlicht e outros autores da Wikimedia Commons · licenças CC0, CC BY ou CC BY-SA.

<!-- notes -->
**Apoio ao professor.** Segunda metade das fontes, mais a bibliografia básica do plano de ensino e os créditos das fotos. Os logotipos de IEA e DOE usados na aula são selos de texto, não os logotipos oficiais. Se uma URL mudar, atualize esta tabela antes da próxima turma. Quando o sandbox puder acessar o Wikimedia Commons, substitua os diagramas por fotos reais de chiller, painel SCADA e torre de resfriamento de prédio comercial, todas com licença livre, e acrescente o crédito de cada autor aqui.
<!-- /notes -->
