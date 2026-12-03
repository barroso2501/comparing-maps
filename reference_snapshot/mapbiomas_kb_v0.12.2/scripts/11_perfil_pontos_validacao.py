"""
Perfil descritivo do conjunto de pontos de validação MapBiomas Brasil (LULC 30 m).

Entrada : CSV baixado de brasil.mapbiomas.org/downloads/pontos-de-validacao/
          (mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv; zip enviado por Mario em 2026-12-03,
          sha256 do CSV começa com e0ad3451ff3724ba).
Saída   : texto no terminal (estrutura, anos, classes, concordância, borda, pesos, flags).
Uso     : python3 -I perfil_pontos_validacao.py <caminho_do_csv>
Ambiente: Python 3.13, pandas 3.0.5. Não acessa rede nem GEE; não calcula acurácia de mapa.

Este script só descreve a REFERÊNCIA. Acurácia da col. 11 exige os valores do mapa nos pontos (GEE).
"""
import sys
import pandas as pd

# --- 1. Leitura: tudo como texto, para não perder códigos nem converter vírgulas decimais errado
arq = sys.argv[1]
d = pd.read_csv(arq, dtype=str, encoding="utf-8")
print("linhas x colunas:", d.shape, "| TARGETID únicos:", d.TARGETID.nunique())

# --- 2. Anos presentes: colunas CLASS_<ano>; conta quantos pontos têm classe em cada ano
anos = [c[6:] for c in d.columns if c.startswith("CLASS_") and c[6:].isdigit()]
print("anos nas colunas:", anos[0], "a", anos[-1])
for a in anos[-3:]:
    print(f"  {a}: pontos com classe = {d['CLASS_'+a].notna().sum()}")

# --- 3. Atributos de ponto (estrato, bioma, flags)
for c in ["BIOMA_250K", "DECLIVIDAD", "CONCORD", "AMOSTRAS", "AMOSTRA_AM", "CLASS_NAME", "SPRCLASSE"]:
    print(f"\n== {c}\n{d[c].value_counts(dropna=False).to_string()}")
print("\nsupercartas (CARTA_2):", d.CARTA_2.nunique())
print("pontos revisados (ID_REVISAO):", d.ID_REVISAO.notna().sum(),
      d[d.ID_REVISAO.notna()].BIOMA_250K.value_counts().to_dict())
print("'Treinamento' por bioma:", d[d.AMOSTRAS == "Treinamento"].BIOMA_250K.value_counts().to_dict())

# --- 4. Pesos: vírgula decimal; testa se peso = 1/probabilidade e converte soma em área (pixel 30 m)
peso = d.PESO_AMOS.str.replace(",", ".").astype(float)
prob = d.PROB_AMOS_.str.replace(",", ".").astype(float)
print("\npeso = 1/prob em", round((abs(peso * prob - 1) < 1e-3).mean() * 100, 2), "% dos pontos")
print("soma dos pesos:", round(peso.sum()), "-> área se pixel 30 m (km²):", round(peso.sum() * 900 / 1e6))

# --- 5. Formato longo 1985–2022 (anos com cobertura completa), para concordância e borda por classe
anos_full = [a for a in anos if d["CLASS_" + a].notna().all()]
L = pd.concat([pd.DataFrame({"id": d.TARGETID, "bioma": d.BIOMA_250K, "ano": int(a),
                             "cls": d["CLASS_" + a], "cnt": d["COUNT_" + a].astype(int),
                             "brd": d["BORDA_" + a].astype(int)}) for a in anos_full])

def resumo(df):
    # fração de ponto-anos com 3 votos, com 1 voto, e marcados como borda
    return df.groupby("cls").agg(n=("id", "size"),
                                 cnt3=("cnt", lambda s: (s == 3).mean()),
                                 cnt1=("cnt", lambda s: (s == 1).mean()),
                                 borda=("brd", "mean")).sort_values("n", ascending=False).round(3)

print("\nBrasil, por classe:\n", resumo(L).to_string())
print("\nCerrado, por classe:\n", resumo(L[L.bioma == "CERRADO"]).to_string())
print("\nPor ano:\n", L.groupby("ano").agg(cnt3=("cnt", lambda s: (s == 3).mean()),
                                         nao_obs=("cls", lambda s: (s == "NÃO OBSERVADO").mean())).round(3).to_string())

# --- 6. Borda: varia no tempo ou é atributo fixo do ponto?
B = d[["BORDA_" + a for a in anos_full]].astype(int)
print("\nborda constante na série:", round((B.nunique(axis=1) == 1).mean(), 3),
      "| borda=1 em algum ano:", round((B.max(axis=1) == 1).mean(), 3))
