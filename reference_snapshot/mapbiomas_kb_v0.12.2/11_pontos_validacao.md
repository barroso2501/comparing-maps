> **CÓPIA DATADA — não editar aqui.** Origem: Project "MapBiomas Knowledge Base", arquivo `claude/11_pontos_validacao.md`, base v0.12.2, copiado em 2026-12-03. Referências a `02`, `05`, `06`, `07`, D-números e E-números apontam para documentos daquela base. Se a base mudar, substituir esta cópia e registrar no histórico do `00_LEIA-ME.md` deste projeto.

# Pontos de validação do MapBiomas Brasil (LULC 30 m)

**Criado em:** 2026-12-03 (v0.12) · **Revisto:** 2026-12-03 (v0.12.2, inspeção do CSV e do vetorial) · **Fontes:** página `brasil.mapbiomas.org/downloads/pontos-de-validacao/` (PT) e versão em inglês (`brasil.mapbiomas.org/en/?p=951`); registro Zenodo `10.5281/zenodo.5136666` (v1.0.1); Silva et al. 2020 (ISPRS Archives XLII-3-W12-2020, p. 83); Souza Jr. et al. 2020 (*Remote Sensing* 12(17):2735); **dois arquivos da página PT**, enviados por Mario em 2026-12-03:

| Rótulo nesta ficha | Arquivo | Data interna | sha256 (início) |
|---|---|---|---|
| **CSV** | `mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv` (zip) | 2024-08-20 | `e0ad3451ff3724ba` (CSV) |
| **SHP** | `mapbiomas_85k_points_validation.shp` (zip "vetorial", upload no site 2026-10) | 2023-08-30 | `ee7ce4e244be3255` (zip) |

Documentos da base: ATBD Geral col. 11 (3.5), apêndices Cerrado e Pastagem col. 11 (via `05`, `06`).

**Limites da leitura [O]:** as páginas do MapBiomas e do Zenodo foram lidas por resumo automático; os arquivos do Zenodo não foram baixados. Scripts: `11_perfil_pontos_validacao.py` (perfil do CSV) e `11_compara_versoes_pontos.py` (CSV × SHP); Python 3.13, pandas 3.0.5, pyshp 3.1.11.

**Escopo (decisão de Mario, 2026-12-03):** a base documenta o conjunto de pontos, mas **não fará a revisão da acurácia do MapBiomas** (recálculo da acurácia da col. 11 com estes pontos).

Marcas epistêmicas como no `00_LEIA-ME.md`. Nesta ficha, **[O]** também indica observação direta nos arquivos de pontos.

## 1. O que é

- Conjunto de referência da avaliação de acurácia da **Cobertura 30 m**; segundo a página, o único produto com acurácia consolidada [D].
- Produzido pelo **LAPIG/UFG**. **Citação:** Parente, L. L.; Matos, A. P. S.; Baumann, L. R. F.; Lopes, V.; Silva, E. B.; Nogueira, S. H. M.; Mesquita, V. V.; Ferreira Jr., L. G. (2021). *Multi-decade land use and land cover samples for Brazil based in a stratified sampling design and visual interpretation of Landsat data (1985–2018)*. Zenodo, DOI 10.5281/zenodo.5136666. É **registro de dados**, não artigo revisado; a publicação de método consta como "em preparação" e não foi localizada [L]. "openaire, v. 1, p. 1–10" é provavelmente a indexação do Zenodo no OpenAIRE [H].
- Licença CC BY 4.0 [D].

## 2. Desenho amostral

- **85.152 pontos**, os mesmos `TARGETID` nas duas versões [O].
- **Estratos: 127 supercartas × 6 classes de declividade** (`CARTA_2`; `DECLIVIDAD` D1–D6) [O]. As duas descrições das fontes ("127 regiões regulares × 6 classes SRTM" no Zenodo; "supercartas × declividade EMBRAPA" na página) são o mesmo desenho (D35 resolvida).
- Por bioma (CSV, `BIOMA_250K`): Amazônia 35.289; Cerrado 20.851; Mata Atlântica 14.481; Caatinga 9.955; Pampa 2.570; Pantanal 2.006 [O]. Os **20.851 do Cerrado** são os citados no apêndice Cerrado col. 11. **Atenção:** o `BIOMA_250K` do SHP é idêntico ao `BIOMA_500K` do CSV (Cerrado 21.290), e difere do `BIOMA_250K` do CSV em 4,8% dos pontos [O]. O mesmo nome de campo tem conteúdos diferentes nas duas versões (D40).
- **Dimensionamento [D, página]:** mínimo de 500 pontos por supercarta, Bonferroni, margem de 5% a 95% por supercarta, ~0,5% para o país.
- **Pesos [O]:**
  - CSV: `PESO_AMOS` = 1/`PROB_AMOS_` em 100% dos pontos; soma × 900 m² ≈ 8,51 milhões de km² (área do Brasil): **peso em pixels de 30 m**.
  - SHP: `PESO_AMOS` = 1/`PROB_AMOS` em 99,98%, mas `PROB_AMOS` está arredondado a 5 casas (perde precisão); soma × 900 m² ≈ 8,94 milhões de km²; unidade não confirmada [L]. O SHP tem também `AREA_KM2` (área do município ou estrato, não verificado) [L].
  - **Os pesos das duas versões não coincidem em nenhum ponto** (correlação −0,08) [O]. Não são intercambiáveis (D40).
- **Histórico [D]:** Souza Jr. et al. (2020) avaliaram a col. 4 com cerca de 75.000 pixels (acurácia média de 89%, de 73% a 95% entre biomas), provavelmente uma versão anterior [H].

## 3. Interpretação

- **TVI** do LAPIG/UFG; por ponto e ano: duas imagens Landsat, NDVI MODIS e alta resolução do Google Earth; critérios em Silva et al. (2020) [D].
- **Três intérpretes independentes** por ponto [D]. Discordâncias: **supervisor** segundo a página; o Zenodo só registra votos (D36).
- **Perfil dos intérpretes:** "especialistas" segundo os ATBDs da col. 11 [D]; intérpretes **experientes e inexperientes** segundo Silva et al. (2020) [D]; **estudantes com treinamento prévio, com vieses verificados** [E] (`07`, E04; D17).
- **Pré-2000:** sem MODIS nem alta resolução antes de 2000, esperava-se mais ambiguidade; a concordância **não cai** nesse período, exceto em 1985 (seção 8.3). Isso não exclui erro sistemático.

## 4. Legenda da referência

- **CSV:** `CLASS_<ano>` traz **nomes em português**; **SHP:** traz **códigos** da legenda MapBiomas [O]. A página diz "código/ID da legenda" para os três formatos [D]; vale só para o SHP (D39).
- **Correspondência nome → código**, derivada cruzando as duas versões ponto a ponto (1985–2022; "fração" = ponto-anos em que o nome do CSV coincide com esse código no SHP) [O]:

| Nome (CSV) | Código (SHP) | Fração |
|---|---|---|
| Formação Florestal | 3 | 0,99 |
| Floresta Inundável | 6 | 1,00 |
| Formação Savânica | 4 | 0,96 |
| Mangue | 5 | 0,99 |
| Formação Campestre | 12 | 0,98 |
| Campo Alagado e Área Pantanosa | 11 | 0,99 |
| Restinga Herbácea | 50 | 0,91 |
| Afloramento Rochoso | 29 | 0,91 |
| Outra Formação Não Florestal | 13 | 1,00 |
| Pastagem | 15 | 0,99 |
| Lavoura Temporária | 19 | 1,00 |
| Cana | 20 | 1,00 |
| Lavoura Perene | 36 | 0,98 |
| Floresta Plantada | 9 | 0,99 |
| Infraestrutura Urbana | 24 | 0,98 |
| Vegetação Urbana | 24 | 0,83 |
| Mineração | 30 | 0,92 |
| Praia e Duna | 23 | 0,98 |
| Apicum | 32 | 0,86 |
| Outra Área Não Vegetada | 25 | 0,78 |
| Aquicultura | 31 | 0,76 |
| Rio, Lago e Oceano | 33 | 0,99 |
| Não Observado | 27 | 0,98 |

  Frações abaixo de 1 refletem as revisões do CSV (seção 7), não ambiguidade da tabela. **Vegetação Urbana não tem código próprio no SHP**: é 24 (Infraestrutura Urbana) na versão de 2023 [O]. Os códigos 19 e 20 seguem a legenda das coleções antigas (19 = lavoura temporária, 20 = cana) e não a da col. 11 (D09, `04`).
- A legenda **difere da do Zenodo** (20 classes): separa Floresta Inundável, Campo Alagado, Restinga Herbácea e Cana [O].
- **Sem correspondente na referência:** Mosaico de Usos (21), Soja (39), Outras Lavouras Temporárias (41), Savana Inundável (7), Formação Herbácea e Arbustiva (77), Marisma (84), Parque Eólico (91), entre outras [O]. Como entram na matriz de confusão da col. 11 não está documentado [L] (D37).
- **Limitações declaradas no Zenodo [D]:** parte do Campo inclui pastagem no Pampa e no Pantanal; mineração amostrada só no entorno de AHK e CPRM; "Não observado" excluído dos pesos.

## 5. Estrutura dos arquivos [O]

| Campo | CSV (135 colunas) | SHP (126 campos, pontos WGS84) |
|---|---|---|
| `TARGETID` | sim | sim |
| `LON`, `LAT` | corretos | **trocados**: `LON` contém a latitude e `LAT` a longitude; a **geometria** está correta |
| `BIOMA_250K` | bioma (Cerrado 20.851) | = `BIOMA_500K` do CSV (Cerrado 21.290) |
| `BIOMA_500K` | sim | não |
| `CLASS_<ano>` | nomes; 1985–2023 (2023 só em 4.053 pontos) | códigos; 1985–2022 |
| `COUNT_<ano>`, `BORDA_<ano>` | sim (0 quando o ano está vazio) | sim |
| `CARTA_2`, `DECLIVIDAD` | sim | sim |
| probabilidade e peso | `PROB_AMOS_`, `PESO_AMOS` (vírgula decimal) | `PROB_AMOS` (5 casas), `PESO_AMOS` |
| município | não | `CD_MUN`, `NM_MUN`, `SIGLA`, `AREA_KM2` |
| `CONCORD` | 1–4 por ponto, sem documentação | não |
| `AMOSTRAS`, `AMOSTRA_AM` | "Treinamento" / 1 em 9.999 pontos | **não** |
| `ID_REVISAO`, `FID` | 4.053 pontos "col4_revisao" | não |
| `PRODES_AM`, `SOS_MA`, `SPRCLASSE`, `CLASS_NAME` | sim | não |

Ambos têm o ponto-ano com erro de codificação ("FORMAÇ��O FLORESTAL", `TARGETID` 70382, 1992) [O].

## 6. Versões e período

| Fonte | Período | Observação |
|---|---|---|
| Zenodo v1.0.1 | 1985–2018 [D] | publicado 2021-07; modificado 2024-07 |
| Página MapBiomas (EN) | 1985–2022 [D] | — |
| Página MapBiomas (PT) | 1985–2024 [D] | menciona Coleção 9; diz que os três formatos têm o mesmo conteúdo |
| **SHP** (página PT) | **1985–2022** [O] | arquivos de 2023-08-30; versão **anterior** ao CSV |
| **CSV** (página PT) | **1985–2022 completo; 2023 só em 4.053 pontos; sem 2024** [O] | 2024-08-20; versão revisada ("edited") |

- **Nenhum arquivo público tem a série 2023–2024 para todos os pontos** [O]. O ATBD Geral col. 11 descreve validação até 2024 (e, em outro trecho, até 2025) com um conjunto que, na forma publicada, só é completo até 2022. Ou a equipe usou uma versão não publicada, ou o texto do ATBD não corresponde aos dados [H]. Ver D34 e D14.
- O "upload 2026-10" do vetorial é a data de publicação no site, não da versão: o conteúdo é de 2023 [O].
- **A página afirma que os três formatos têm o mesmo conteúdo; não têm** (seção 7) [O]. Ver D40.

## 7. CSV × SHP: o que mudou entre as versões [O]

- **Classes:** 98,6% dos ponto-anos (1985–2022) coincidem depois da tradução nome → código; 45.741 ponto-anos diferem, em **2.144 pontos**, **todos com `ID_REVISAO`** (Caatinga 1.793, Mata Atlântica 339, outros 13). A revisão "col4_revisao" do CSV é a fonte das diferenças.
- **`COUNT_`** igual em 97,5% e **`BORDA_`** em 98,8% dos ponto-anos.
- **Vegetação Urbana** foi separada de Infraestrutura Urbana no CSV.
- **Pesos** totalmente diferentes (seção 2).
- **Campos exclusivos do CSV:** `AMOSTRAS`/`AMOSTRA_AM` ("Treinamento"), `CONCORD`, `ID_REVISAO`. A marca "Treinamento" **não existe** no SHP (D38).

**Consequência prática:** para usar os pontos, escolher **uma** versão e declará-la (arquivo e hash). O CSV é o mais recente e o mais completo em atributos; o SHP é o único com códigos. Usar a geometria do SHP, não os campos `LON`/`LAT`.

## 8. Achados da inspeção do CSV [O]

### 8.1 Pontos marcados como "Treinamento"

- **9.999 pontos** com `AMOSTRAS = "Treinamento"` e `AMOSTRA_AM = 1`: Amazônia 9.876, Cerrado 119, Pantanal 4; 9.989 na Amazônia Legal. Ausente no SHP.
- Significado não documentado [L]. Duas leituras [H]: (a) pontos usados no **treinamento dos intérpretes**; (b) pontos cedidos como **amostras de treino da classificação** (provavelmente da Amazônia, dado `_AM`). Em (b), cerca de 28% dos pontos da Amazônia não seriam independentes do mapa. Ver D38.

### 8.2 Concordância por classe (1985–2022, ponto-ano)

| Classe | n | 3 votos | 1 voto | borda |
|---|---|---|---|---|
| Formação Florestal | 1.393.970 | 0,85 | 0,02 | 0,09 |
| Pastagem | 804.123 | 0,66 | 0,05 | 0,14 |
| Formação Savânica | 471.739 | 0,51 | 0,06 | 0,10 |
| Formação Campestre | 151.004 | 0,44 | 0,13 | 0,10 |
| Lavoura Temporária | 144.122 | 0,60 | 0,08 | 0,09 |
| Campo Alagado e Área Pantanosa | 67.530 | 0,09 | 0,37 | 0,13 |
| Rio, Lago e Oceano | 62.544 | 0,67 | 0,12 | 0,25 |
| Floresta Plantada | 36.128 | 0,58 | 0,13 | 0,15 |
| Cana | 29.015 | 0,43 | 0,13 | 0,07 |
| Lavoura Perene | 13.452 | 0,29 | 0,25 | 0,14 |
| Floresta Inundável | 11.375 | **0,00** | 0,66 | 0,14 |
| Afloramento Rochoso | 7.845 | 0,25 | 0,35 | 0,30 |
| Restinga Herbácea | 2.461 | 0,02 | 0,45 | 0,09 |
| Vegetação Urbana | 1.265 | **0,00** | 0,21 | 0,41 |

**Cerrado (3 votos):** Pastagem 0,63; Lavoura Temporária 0,62; Formação Florestal 0,54; **Formação Savânica 0,41; Formação Campestre 0,22**; Lavoura Perene 0,12; Campo Alagado 0,00.

Leitura:
- A ambiguidade se **concentra nas formações naturais não florestais e nas áreas úmidas**, as classes centrais do Cerrado; compatível com a E04 [C]. Mostra desacordo visível, não erro sistemático.
- Floresta Inundável e Vegetação Urbana **nunca têm 3 votos**, e Campo Alagado e Restinga Herbácea quase nunca: provavelmente classes atribuídas na edição, com `COUNT_` herdado [H]. Para elas, `COUNT_` não deve ser lido como concordância.

### 8.3 Concordância por ano

- Fração com 3 votos: 0,63 em 1985; 0,68–0,69 de 1990 a 2015; 0,66–0,67 de 2018 a 2022. "Não observado": 5,8% em 1985, < 1% nos demais anos.

### 8.4 Borda e `CONCORD`

- A borda é quase fixa por ponto: 88% dos pontos têm o mesmo valor em toda a série; 17% são borda em algum ano.
- `CONCORD` (1–4) acompanha a média de `COUNT_` para 1–3; o valor **4** (28.941 pontos) tem significado desconhecido [L].
- 29,7% dos pontos mudam de classe ao menos uma vez entre 1985 e 2022.

## 9. Acurácias reportadas com este conjunto (col. 11) [D]

- Brasil, nível 1: 93,4% (alocação 5,0%, quantidade 1,5%); nível 2: 89,5%; nível 1 de 85,9% a 95,9% entre biomas (ATBD Geral col. 11; `05`).
- Cerrado: 20.851 amostras (confere com o `BIOMA_250K` do CSV, não com o do SHP [O]); nível 1 89,6%; nível 2 79,9% (`06`).
- Pastagem: acurácia do usuário > 90%; omissão ~25% no início e ~12% nos anos recentes (`06`).
- Os arquivos públicos não cobrem os anos que o ATBD diz validar (seção 6).

## 10. O que um revisor contestaria (teste crítico)

1. **Estratos geográficos, não temáticos:** poucos pontos em classes raras e em mudanças; intervalos largos por classe rara; acurácia de transições sem precisão útil [C].
2. **Concordância não é acerto:** erros sistemáticos aparecem como consenso [C]; em quatro classes editadas, `COUNT_` nem mede a concordância da classe final [H].
3. **Independência:** 9.999 pontos "Treinamento", quase todos na Amazônia, só no CSV [L].
4. **Versões não rastreáveis:** duas versões na mesma página, com classes, pesos e campos de bioma diferentes, sem histórico; não se sabe qual foi usada em cada coleção [L].
5. **Referência reaproveitada entre coleções**, com os mesmos erros de referência [H].
6. **Erro de referência herdado** nas áreas ajustadas por erro [C].
7. **Período:** nenhum arquivo público cobre 2023–2024 para todos os pontos [O].

## 11. Usos recomendados em projetos

- **Escolher e declarar a versão** (arquivo e hash); não misturar pesos ou campos de bioma das duas.
- **Área ajustada por erro** com os pesos da versão escolhida, reportando que o erro de referência não está incluído e que a unidade dos pesos do SHP não está confirmada.
- **Ao cruzar com um mapa MapBiomas:** usar a tabela da seção 4 com cuidado (os códigos 19 e 20 da referência seguem a legenda antiga) e decidir explicitamente como tratar 21, 39/41 e as classes ausentes; usar a geometria do SHP, não `LON`/`LAT`.
- **Sensibilidade:** comparar resultados com todos os pontos × só `COUNT_ = 3` e `BORDA_ = 0`; na Amazônia, × sem "Treinamento".
- **Não usar** a acurácia oficial para transições lentas, classes ausentes da referência ou 2023–2025 (`07`, E04).
- **Para transições-alvo**, montar validação própria estratificada por mudança, com especialistas e categoria "incerto".

## 12. Lacunas e como fechá-las

| Lacuna | Como fechar |
|---|---|
| Vieses verificados e perfil dos intérpretes | Material da coordenação (apresentação, Mario, 2026-12-03); depois migrar E04 para [D] |
| Significado de "Treinamento" (D38) | Equipe de acurácia / LAPIG |
| Versão usada na col. 11 e série 2023–2024 (D34) | Equipe de acurácia / LAPIG |
| Diferenças entre versões, pesos, campo de bioma (D40) | Dicionário de dados e histórico de versões |
| `CONCORD = 4`, revisão "col4_revisao", classes editadas | Equipe de acurácia / LAPIG |
| Tratamento de 21, 39, 41, 7, 77, 84 e 91 na matriz (D37) | Código do `brazil-accuracy` (D07); ATBD Geral 3.5 |
| Publicação metodológica revisada | LAPIG |

O recálculo da acurácia da col. 11 está **fora do escopo** da base (decisão de 2026-12-03).
