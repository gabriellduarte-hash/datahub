"""Os números grandes do topo do painel.

O erro que motivou: "mil" dividia por 10 mil, e a soma de R$ 606.211,39 de uma
planilha de vendas aparecia como "60,62 mil", dez vezes menos.
"""

import pytest

from engine.formato import compacto


@pytest.mark.parametrize("valor, esperado", [
    (9876, "9.876"),
    (12345.6, "12,35 mil"),
    (606211.39, "606,2 mil"),
    (999999, "1,00 mi"),
    (999_000, "999,0 mil"),
    (1_500_000, "1,50 mi"),
    (9_321_770.80, "9,32 mi"),
    (250_000_000, "250,0 mi"),
    (3_200_000_000, "3,20 bi"),
    (-45_000, "-45,00 mil"),
    (12.5, "12,50"),
])
def test_compacto_divide_pelo_tamanho_certo(valor, esperado):
    assert compacto(valor) == esperado


def test_compacto_em_reais():
    assert compacto(606211.39, "BRL") == "R$ 606,2 mil"


# ----- moeda com o espaço não separável do Excel -----

def test_moeda_do_excel_com_espaco_nao_separavel(tmp_path):
    """ "R$ 1.299,00" com U+00A0 depois do R$ virava texto, e o painel somava a Qtd no lugar do Valor."""
    import duckdb

    from engine import area as areas

    caminho = tmp_path / "vendas.csv"
    linhas = ["Data;Qtd;Valor"] + [f"0{1 + i % 9}/11/2026;1;R$ {1 + i}.{i % 10}99,00" for i in range(40)]
    caminho.write_text("﻿" + "\r\n".join(linhas) + "\r\n", encoding="utf-8")
    con = duckdb.connect()
    area = areas.nova("t")
    item = areas.adicionar_arquivo(con, area, caminho, "vendas.csv")
    valor = next(c for c in item["perfil"]["colunas"] if c["nome"] == "Valor")
    assert valor["tipo"] == "moeda" and valor["papel"] == "metrica"
    areas.normalizar(con, area, item["id"], [s["passo"] for s in item["sugestoes"] if s["marcada"]], {})
    limpa = areas.nomes(item["id"])[1]
    soma, vazios = con.execute(f'SELECT sum("Valor"), count(*) - count("Valor") FROM "{limpa}"').fetchone()
    esperado = sum(float(f"{1 + i}{i % 10}99.00") for i in range(40))
    assert vazios == 0 and abs(float(soma) - esperado) < 0.01
