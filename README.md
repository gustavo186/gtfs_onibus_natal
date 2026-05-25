# GTFS Natal / Parnamirim

Feed GTFS estimado para linhas de transporte publico de Natal, Parnamirim e conexoes associadas no Rio Grande do Norte.

Este repositório foi preparado com apoio do Claude Code. O feed foi reconstruido a partir de dados coletados publicamente e pos-processados para gerar arquivos no formato GTFS.

## Arquivos

- `gtfs_natal.zip`: pacote GTFS pronto para consumo.
- `gtfs_txt/`: arquivos GTFS descompactados para inspeção no GitHub.
- `gtfs_txt/routes.txt`: cadastro das rotas/linhas.

O arquivo GTFS contem:

| Arquivo | Registros |
|---|---:|
| `stops.txt` | 1.015 |
| `routes.txt` | 250 |
| `trips.txt` | 18.500 |
| `stop_times.txt` | 1.642.171 |
| `shapes.txt` | trajetos estimados por sequencia de paradas |
| `agency.txt` | 1 |
| `calendar.txt` | 1 |
| `feed_info.txt` | 1 |

## Observacoes importantes

- Os horarios em `stop_times.txt` sao sinteticos, gerados em intervalos regulares entre 05:00 e 23:00. Eles nao devem ser tratados como horarios oficiais.
- As geometrias em `shapes.txt` sao estimadas ligando as paradas em ordem de atendimento. Elas servem para visualizacao da rota, mas nao representam necessariamente o trajeto viario oficial.
- As paradas foram geocodificadas por multiplas fontes. Para a UFRN, existem entradas manuais de paradas do campus usadas para completar linhas circulares e corrigir paradas sem coordenadas.
- O feed nao substitui publicacao oficial de orgaos gestores de transporte.
- Algumas paradas fora da area imediata de Natal foram mantidas por representarem rotas intermunicipais.

## Validacao local

Checkup executado em 2026-05-25:

- `stop_ids` orfaos: 0
- `routes` orfas: 0
- viagens com menos de 2 `stop_times`: 0
- paradas a mais de 100 km de Natal: 5

## Licenca e uso

Use com cautela para pesquisa, analise exploratoria e desenvolvimento. Antes de uso operacional, recomenda-se validar o feed contra fontes oficiais e ferramentas de validacao GTFS.
