"""O que é esta coluna: a escolha do usuário decide papel, agregação e R$ de uma vez.

O caso que motivou: uma planilha de vendas exportada do Excel perdeu o "R$" do
Valor (sobrou só o espaço não separável), e a Referência do produto não era
reconhecida como código.
"""

import duckdb
import pytest

from engine import area as areas
from engine import natureza
from engine.limites import LOCAL
from engine.perfil import PerfilColuna

VENDAS = """Data;Pedido;Marca;Referência;Qtd;Valor
""" + "".join(
    f"{1 + i % 28:02d}/11/2026;16801{i:05d}-01;{['Seculus', 'Mondaine', 'Timex'][i % 3]};"
    f"{['39008G0SVNC2', '40012LPMVDE1', 'TW2Y99400', '44330G0SVNA1'][i % 4]};{1 + i % 2}; {100 + i}.{i % 10}99,00\n"
    for i in range(300)
)


@pytest.fixture
def vendas(tmp_path):
    caminho = tmp_path / "vendas.csv"
    caminho.write_text("﻿" + VENDAS, encoding="utf-8")
    con = duckdb.connect()
    area = areas.nova("t")
    item = areas.adicionar_arquivo(con, area, caminho, "vendas.csv")
    return con, area, item


def coluna(perfil, nome):
    return next(c for c in perfil["colunas"] if c["nome"] == nome)


def analisar(con, area, item, escolhas):
    areas.normalizar(con, area, item["id"], [s["passo"] for s in item["sugestoes"] if s["marcada"]], escolhas)
    areas.analisar(con, area, LOCAL)
    return area["analise"]


def test_a_triagem_ja_vem_preenchida(vendas):
    _, _, item = vendas
    detectadas = {c["nome"]: c["natureza"] for c in item["perfil"]["colunas"]}
    assert detectadas["Data"] == "data"
    assert detectadas["Marca"] == "grupo"
    assert detectadas["Valor"] == "soma"  # sem R$ no arquivo, o hub não tem como saber que é dinheiro


def test_dinheiro_sem_simbolo_ganha_rs_e_codigo_vira_identificador(vendas):
    con, area, item = vendas
    antes = analisar(con, area, item, {})
    assert "R$" not in next(r["valor"] for r in antes["resumo"] if r["icone"] == "metrica")

    depois = analisar(con, area, item, {"Valor": "dinheiro", "Referência": "codigo"})
    topo = next(r for r in depois["resumo"] if r["icone"] == "metrica")
    assert topo["rotulo"] == "soma de Valor" and topo["valor"].startswith("R$ ")
    assert depois["unidades"]["Valor"] == "BRL"
    assert coluna(depois["perfil_limpo"], "Referência")["papel"] == "id"
    assert coluna(depois["perfil_limpo"], "Valor")["natureza"] == "dinheiro"
    # a triagem (perfil depois da normalização) mostra o mesmo
    assert coluna(item["perfil_limpo"], "Valor")["natureza"] == "dinheiro"


def test_numero_de_media_e_numero_de_soma(vendas):
    con, area, item = vendas
    analise = analisar(con, area, item, {"Valor": "media"})
    assert coluna(analise["perfil_limpo"], "Valor")["agregacao"] == "media"
    assert next(r for r in analise["resumo"] if r["icone"] == "metrica")["rotulo"] == "média de Valor"


def test_a_escolha_vale_mais_que_o_grao():
    """Numa tabela em que cada linha é uma música, o padrão é a média; "Número (soma)" continua somando."""
    from tests.test_grao import MUSICAS, tabela
    from engine import pipeline

    con, _ = tabela(MUSICAS)
    padrao = pipeline.analisar(con, "t", {}, {}, None, None, LOCAL)
    assert padrao["grao"]["tipo"] == "entidade"
    assert coluna(padrao["perfil_limpo"], "streams")["agregacao"] == "media"

    escolhido = pipeline.analisar(con, "t", {}, {}, None, {"streams": "soma"}, LOCAL)
    assert coluna(escolhido["perfil_limpo"], "streams")["agregacao"] == "soma"
    assert coluna(escolhido["perfil_limpo"], "bpm")["agregacao"] == "media"  # sem escolha, segue o grão


def test_quem_era_dinheiro_e_virou_numero_perde_o_rs():
    assert natureza.unidades({"Valor": "BRL", "Taxa": "%"}, {"Valor": "soma"}) == {"Taxa": "%"}
    assert natureza.unidades({}, {"Valor": "dinheiro"}) == {"Valor": "BRL"}


def test_papel_antigo_continua_valendo(vendas):
    con, area, item = vendas
    analise = analisar(con, area, item, {"Pedido": "categoria"})
    assert coluna(analise["perfil_limpo"], "Pedido")["papel"] == "categoria"
    assert coluna(analise["perfil_limpo"], "Pedido")["natureza"] == "grupo"


@pytest.mark.parametrize("papel, tipo, agregacao, unidade, esperado", [
    ("metrica", "moeda", "soma", None, "dinheiro"),
    ("metrica", "decimal", "soma", "BRL", "dinheiro"),
    ("metrica", "percentual", "media", None, "percentual"),
    ("metrica", "inteiro", "media", None, "media"),
    ("metrica", "inteiro", "soma", None, "soma"),
    ("data", "data", "soma", None, "data"),
    ("id", "texto", "soma", None, "codigo"),
    ("categoria", "texto", "soma", None, "grupo"),
    ("indicador", "booleano", "soma", None, "sim_nao"),
    ("texto", "texto", "soma", None, "texto"),
    ("ignorar", "texto", "soma", None, "ignorar"),
])
def test_natureza_detectada(papel, tipo, agregacao, unidade, esperado):
    c = PerfilColuna(posicao=0, nome="x", tipo_duckdb="VARCHAR", nulos=0, vazios_disfarcados=0, distintos=5,
                     vazio=None, sugerir_remover=False, tipo=tipo, papel=papel, agregacao=agregacao)
    assert natureza.detectada(c, unidade) == esperado
