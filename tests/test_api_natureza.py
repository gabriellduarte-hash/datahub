"""Pela API: o que é cada coluna, trocado na triagem."""

from tests.test_natureza import VENDAS, coluna


def test_trocar_pela_api_refaz_o_perfil_e_a_analise(tmp_path):
    from fastapi.testclient import TestClient

    from api import main, sessoes

    sessoes.PASTA = tmp_path / "sessoes"
    sessoes.PASTA.mkdir()
    cliente = TestClient(main.app, raise_server_exceptions=False)
    estado = cliente.post("/api/sessoes", files={"arquivo": ("vendas.csv", ("\ufeff" + VENDAS).encode(), "text/csv")}).json()
    sessao, item = estado["sessao"], estado["tabelas"][0]
    rota = f"/api/sessoes/{sessao}/tabelas/{item['id']}"
    cliente.post(f"{rota}/normalizar", json={"receita": [s["passo"] for s in item["sugestoes"] if s["marcada"]]})

    estado = cliente.post(f"{rota}/naturezas", json={"papeis": {"Valor": "dinheiro", "Lixo": "nao_existe"}}).json()
    tabela = estado["tabelas"][0]
    assert tabela["papeis"] == {"Valor": "dinheiro"}  # escolha desconhecida não é guardada
    assert coluna(tabela["perfil_limpo"], "Valor")["natureza"] == "dinheiro"
    assert next(r for r in estado["analise"]["resumo"] if r["icone"] == "metrica")["valor"].startswith("R$ ")

    estado = cliente.post(f"{rota}/naturezas", json={"papeis": {}}).json()  # voltar ao detectado
    assert coluna(estado["tabelas"][0]["perfil_limpo"], "Valor")["natureza"] == "soma"
    assert "R$" not in next(r for r in estado["analise"]["resumo"] if r["icone"] == "metrica")["valor"]
