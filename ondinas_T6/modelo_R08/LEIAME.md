# Ondinas T6 – Apto 301 a 701: modelo 3D e renders (R08)

## Fonte da geometria
- `QUADRA_ARQ_AP_RESIDENCIAL_ATRIA_PLANTAA1_R08.pdf`, folha 02 (2º ao 7º Pav.), escala 1:75, de 18/12/2026.
  - Local: SharePoint Ondinas › 03-Engenharia › 01-Projetos › 03 - Projetos em Revisão › 2026-12-18 - Entrega QUADRA R08 › Pranchas PDF.
  - O `.dwg` correspondente (`04 3º ao 7º Pav. Tipo.dwg`) é da mesma entrega R08. O conector do SharePoint não baixa `.dwg`, por isso a geometria foi lida do PDF vetorial da mesma revisão.
- Acabamentos: Memorial Descritivo R21, de 13/12/2026.
  - Porcelanato no piso e no rodapé, com padrão amadeirado, coerente com as plantas humanizadas.
  - Paredes brancas foscas e forro de gesso branco.
  - Cortineiro nas aberturas.
  - Esquadrias de alumínio e vidro.
  - Guarda-corpo transparente.

## Pipeline
1. `walls.py`: rasteriza as hachuras e os preenchimentos de parede da prancha e vetoriza as paredes, em metros.
2. `clean.py`: limpa os polígonos das paredes.
3. `prep.py`: define as esquadrias, o piso, a sacada, o forro, os cortineiros e o rodapé, e grava tudo em `scene.json`.
4. `scene.py`: monta a cena e renderiza no Blender/Cycles. Uso: `python scene.py -- living|suite <largura> <amostras> <saida.png> <exposicao>`, com o pacote `bpy` 5.x.

## Conferência
- O arquivo `../00_planta_R08_cameras_conferencia.png` sobrepõe à prancha R08 as paredes do modelo (vermelho), as esquadrias (azul) e as câmeras.
- A área da sacada calculada pelo modelo é 7,11 m². A planta indica 7,44 m².

## Premissas (não constam nas pranchas disponíveis)
- Pé-direito sob o forro: 2,60 m.
- Vergas: 2,20 m nas esquadrias e 2,10 m nas portas.
- Peitoril da J02: 1,00 m.
- Esquadrias em alumínio grafite.
- Altura do guarda-corpo: 1,10 m.
- Mobiliário e decoração seguem as posições do layout da prancha R08. Não fazem parte da entrega (memorial, seção 3).
- A vista externa é um céu neutro, sem paisagem, porque não há referência da vista real.
