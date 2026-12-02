# Monitor, Tracer, split-screen e playback

Referência de uso e comportamento das telas de recepção e do playback, com foco
em CAN FD, agrupamento do Monitor, split-screen e reprodução de logs grandes.

---

## 1. Colunas FD e BRS

Tanto o Monitor quanto o Tracer mostram duas colunas separadas:

| Tela | Colunas |
|---|---|
| Tracer | `ID, Time, Channel, PID, DLC, Data, ASCII, Comment, FD, BRS` |
| Monitor | `ID, Count, Channel, PID, DLC, Data, Period, ASCII, Comment, FD, BRS` |

- **FD** marca frames CAN FD (`is_fd`).
- **BRS** marca o bitrate switch da fase de dados (`bitrate_switch`).
- DLC sozinho não identifica FD: um frame FD de 8 bytes é diferente de um
  clássico de 8 bytes.
- **BRS só existe em FD.** Um log antigo com `bitrate_switch=true` e
  `is_fd=false` é tratado como clássico e não mostra o tick.

Os flags são gravados no JSON/CSV e restaurados ao carregar. Logs antigos sem
esses campos carregam como CAN clássico.

---

## 2. Agrupamento do Monitor

O Monitor agrupa por **ID + interface + formato do frame**:

```text
(can_id, source, is_fd, bitrate_switch)
```

A ordenação é:

```text
ID  →  interface (CAN1, CAN2, ...)  →  Clássico  →  FD sem BRS  →  FD com BRS
```

Exemplo com o mesmo `0x400` na CAN1 em três formatos e um clássico na CAN2:

| # | Count | Channel | PID | DLC | FD | BRS |
|--:|------:|---------|-----|----:|---|---|
| 1 | 30 | CAN1 | 0x400 | 8 | — | — |
| 2 | 20 | CAN1 | 0x400 | 12 | ✓ | — |
| 3 | 1.470 | CAN1 | 0x400 | 64 | ✓ | ✓ |
| 4 | 40 | CAN2 | 0x400 | 8 | — | — |

- **Count** e **Period** são por linha (por formato), não somando formatos.
- O mesmo ID em interfaces diferentes gera linhas diferentes (Source muda).
- O tick de uma linha **não muda**: os flags fazem parte da chave.
- O índice de linhas é reconstruído a partir das colunas FD/BRS após
  repopulações (troca de modo, filtros, split-screen), então frames ao vivo
  atualizam a linha correta sem duplicar.

### Velocidade/bitrate

Não existe agrupamento por velocidade porque o bitrate **não varia por frame**:

- nominal (arbitração) e data (fase rápida) são fixos por barramento enquanto o
  link está de pé;
- o que varia por frame é o **BRS** (usa ou não a fase rápida);
- não há auto-negociação de bitrate em CAN FD;
- mudar a velocidade exige reconfigurar a interface e todos os nós.

O log atual também não armazena o bitrate, então uma coluna de velocidade usaria
a configuração atual dos buses, não a usada na gravação.

---

## 3. Split-screen

- Disponível **somente no modo Monitor**.
- Cria dois painéis, um por canal (ex.: CAN1 à esquerda, CAN2 à direita).
- Ao ativar, os painéis são preenchidos com as mensagens **já recebidas**
  daquele canal, preservando Count, Period, FD e BRS.
- Frames ao vivo continuam entrando apenas no painel do canal de origem.
- Ao trocar para Tracer, o split-screen é desativado; ao voltar para Monitor,
  ele é restaurado nos mesmos canais.
- A troca de modo popula apenas as tabelas visíveis, sem repopular a tabela
  principal escondida.

---

## 4. Playback

### Play All

- Envia todos os frames do buffer de playback (log carregado ou gravação).
- Respeita os timestamps originais (delays entre frames).
- Carregar um log com **File → Load Tracer Log...** já habilita o Play All,
  mesmo sem uma sessão de gravação anterior.
- Se o log tiver frames FD, as interfaces precisam estar com **FD ligado** e o
  **mesmo data bitrate**; caso contrário o playback falha nos primeiros FD e
  aborta após 5 falhas consecutivas.
- O envio usa timeout de 0,2 s por frame.

### Play Selected

- Envia apenas as linhas selecionadas.
- **Não** respeita os timestamps; usa um pacing fixo de 10 ms por frame
  (~100 frames/s).

### Atualizações de interface

O playback roda em uma thread separada. As atualizações de UI são enviadas por
sinais enfileirados para a thread gráfica e limitadas a **20 Hz**:

- o label de progresso (`Playing X/N`) e o destaque da linha não são
  atualizados a cada frame;
- no split-screen o destaque de linha é omitido (as tabelas são agrupadas por
  ID, não cronológicas);
- isso evita warnings de `QBasicTimer` e travamentos em logs grandes.

---

## 5. Massa de teste de 20.000 frames

Arquivos gerados em:

```text
~/CAN Analyzer/saves/traces/
├── two_bus_20k_fd.json      # 20.000 frames (recomendado)
├── two_bus_20k_fd.csv       # mesma massa em CSV
├── two_bus_15s_fd.json      # 7.695 frames, 15 s
├── two_bus_15s_fd.csv
├── gerar_massa_two_bus.py   # gerador da versão de 15 s
└── LEIA-ME_two_bus.txt
```

Distribuição da massa de 20.000:

| Item | Valor |
|---|---:|
| Frames | 20.000 |
| Duração | ~15 s |
| CAN1 | 9.978 |
| CAN2 | 10.022 |
| Clássicos | 12.380 |
| FD com BRS | 7.350 |
| FD sem BRS | 255 |
| IDs estendidos (29-bit) | 60 |
| RTR | 15 |
| IDs únicos (ID + barramento) | 21 |
| Payloads FD | 8, 12, 16, 24, 32, 48 e 64 bytes |

Cobre períodos de 5, 10, 20, 50, 100, 200, 500 e 1000 ms, IDs estendidos, um
RTR (`0x7DF`) e FD curto (8 bytes) com e sem BRS.

### Como carregar

1. **File → Load Tracer Log...**
2. Selecione `two_bus_20k_fd.json`.
3. O app muda para o modo Tracer e mostra as 20.000 linhas.
4. Clique em **Tracer/Monitor** para ver o agrupamento (27 linhas, pois cada
   ID aparece em um único formato).
5. Ative o split-screen para separar CAN1/CAN2.

### Como transmitir de verdade

1. Conecte as duas interfaces.
2. Deixe as duas em **modo Normal** (Listen Only desligado) e com ACK.
3. Ligue **FD** nas duas e use o **mesmo data bitrate** (ex.: 2 Mbit/s no
   SocketCAN).
4. Mantenha os nomes dos buses como `CAN1` e `CAN2` (é o `source` do arquivo).
5. Com o log carregado, clique em **▶ Play All**.

O limite do Tracer é 20.000 linhas (Settings → Performance). Frames recebidos
ao vivo durante o playback empurram as linhas mais antigas para fora. Aumente o
limite se quiser manter tudo.

### Tempos medidos (headless)

| Etapa | Tempo |
|---|---:|
| Carregar JSON (20.000) | ~123 ms |
| Inserir 20.000 linhas no Tracer | ~946 ms |
| Popular Monitor (27 grupos) | ~200 ms |
| Popular split-screen (27 + 27) | ~70 ms |

---

## 6. Validação

- Suíte automatizada: **192 testes** passando (`pytest`).
- Validação com hardware real (CANable 2.5 / gs_usb): Play All de 20.000
  frames, split-screen aberto, troca Tracer ↔ Monitor durante o playback.
- Maior bloqueio do event loop durante a troca de modo: **~0,93 s** (inserção
  das 20.000 linhas do Tracer). Não é travamento; é a montagem da tabela.
- Sem avisos de `QBasicTimer` após a correção.

Relatório detalhado da sessão:
[`docs/reports/2026-12-02-monitor-split-playback.md`](reports/2026-12-02-monitor-split-playback.md).

---

## 7. Limitações conhecidas

- **Bitrate não é gravado no log.** O Monitor não mostra velocidade; se for
  adicionado no futuro, usará a configuração atual do bus.
- **Mesmo ID nas duas interfaces:** com os dois canais no mesmo barramento
  físico, o playback de um frame pode ser recebido pelo outro canal. O Monitor
  mostra uma linha por interface (Source diferente), o que é esperado.
- **Split-screen só no Monitor.** O Tracer é sempre cronológico e em tela
  cheia.
- **Playback de FD** exige FD habilitado e data bitrate igual nas interfaces.
