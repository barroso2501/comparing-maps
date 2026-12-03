"""
Compara as duas versões públicas dos pontos de validação MapBiomas Brasil baixadas da página
brasil.mapbiomas.org/downloads/pontos-de-validacao/ (enviadas por Mario em 2026-12-03):

  SHP: mapbiomas_85k_points_validation.shp (zip "vetorial", sha256 do zip ee7ce4e244be3255…; arquivos internos 2023-08-30)
  CSV: mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv (sha256 e0ad3451ff3724ba…; data interna 2024-08-20)

Uso     : python3 -I compara_csv_shp.py <shp> <csv>
Ambiente: Python 3.13, pandas 3.0.5, pyshp (pip install pyshp). Sem rede, sem GEE.
Saída   : texto no terminal — coordenadas, bioma, tabela nome (CSV) -> código (SHP), concordância de classe,
          COUNT, BORDA e pesos entre as versões.
"""
import sys
import numpy as np
import pandas as pd
import shapefile  # pyshp

shp_path, csv_path = sys.argv[1], sys.argv[2]

# --- 1. SHP: atributos + geometria (x, y do ponto)
r = shapefile.Reader(shp_path)
campos = [f[0] for f in r.fields[1:]]
S = pd.DataFrame(r.records(), columns=campos)
xy = np.array([s.points[0] for s in r.shapes()])
S["gx"], S["gy"] = xy[:, 0], xy[:, 1]
print("SHP:", S.shape, "| anos:", min(c[6:] for c in campos if c.startswith("CLASS_")),
      "a", max(c[6:] for c in campos if c.startswith("CLASS_")))
# o atributo LON deveria ser igual a x da geometria; se bate com y, LON/LAT estão trocados
print("atributo LON = x da geometria:", np.isclose(S.LON, S.gx).mean(),
      "| = y da geometria:", np.isclose(S.LON, S.gy).mean())

# --- 2. CSV e junção por TARGETID
C = pd.read_csv(csv_path, dtype=str)
C["TARGETID"] = C.TARGETID.astype(int)
S["TARGETID"] = S.TARGETID.astype(int)
m = C.merge(S, on="TARGETID", suffixes=("_c", "_s"))
print("TARGETID em comum:", len(m), "| só CSV:", len(set(C.TARGETID) - set(S.TARGETID)),
      "| só SHP:", len(set(S.TARGETID) - set(C.TARGETID)))
print("geometria SHP = LON do CSV (dif. máx.):", np.abs(m.LON_c.astype(float) - m.gx).max())

# --- 3. Campo de bioma: qual coluna do CSV corresponde ao BIOMA_250K do SHP
print("CSV BIOMA_500K = SHP BIOMA_250K:", (m.BIOMA_500K == m.BIOMA_250K_s).mean(),
      "| CSV BIOMA_250K = SHP BIOMA_250K:", round((m.BIOMA_250K_c == m.BIOMA_250K_s).mean(), 4))

# --- 4. Tabela nome -> código: para cada nome do CSV, o código mais frequente no SHP no mesmo ponto-ano
anos = [str(a) for a in range(1985, 2023)]
nomes = pd.concat([m[f"CLASS_{a}_c"] for a in anos], ignore_index=True)
codigos = pd.concat([m[f"CLASS_{a}_s"].astype(str) for a in anos], ignore_index=True)
cw = pd.crosstab(nomes, codigos)
tab = pd.DataFrame({"codigo": cw.idxmax(axis=1),
                    "frac_coincidente": (cw.max(axis=1) / cw.sum(axis=1)).round(4),
                    "n_ponto_anos": cw.sum(axis=1)}).sort_values("n_ponto_anos", ascending=False)
print("\nnome (CSV) -> código (SHP):\n", tab.to_string())

# --- 5. Concordância entre versões depois da tradução nome -> código
mapa = tab.codigo.to_dict()
dif = pd.Series(0, index=m.index)
for a in anos:
    dif += (m[f"CLASS_{a}_c"].map(mapa) != m[f"CLASS_{a}_s"].astype(str)).astype(int)
tot = len(m) * len(anos)
print("\nponto-anos com classe igual:", round(1 - dif.sum() / tot, 5), "| diferentes:", int(dif.sum()))
print("pontos com alguma diferença:", int((dif > 0).sum()),
      "| desses com ID_REVISAO:", int(((dif > 0) & m.ID_REVISAO.notna()).sum()),
      "| por bioma:", m[dif > 0].BIOMA_250K_c.value_counts().to_dict())
for v in ["COUNT", "BORDA"]:
    igual = sum((m[f"{v}_{a}_c"].astype(int) == m[f"{v}_{a}_s"].astype(int)).sum() for a in anos) / tot
    print(f"{v} igual:", round(igual, 5))

# --- 6. Pesos: comparáveis entre versões?
pc = m.PESO_AMOS_c.str.replace(",", ".").astype(float)
ps = m.PESO_AMOS_s.astype(float)
print("\nsoma pesos CSV:", round(pc.sum()), "| SHP:", round(ps.sum()),
      "| pesos iguais:", np.isclose(pc, ps, rtol=1e-6).mean(), "| correlação:", round(np.corrcoef(pc, ps)[0, 1], 3))
print("SHP PROB_AMOS valores distintos (precisão):", m.PROB_AMOS.nunique())
