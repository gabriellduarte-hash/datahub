"""O que é esta coluna: uma escolha só, em palavras do dia a dia.

A triagem pedia o papel (métrica, categoria, identificador...), e o hub decidia
sozinho se a coluna soma ou tira média e se é dinheiro. Medido nas 274 colunas
do gabarito (.build/experimento/passo10), o tipo sozinho não decide o papel: um
inteiro pode ser quantidade, nota, código ou 0/1. Por isso a escolha junta as
três coisas: cada natureza diz o papel, a agregação e a unidade.

O hub preenche a natureza detectada; o usuário troca só o que estiver errado.
A escolha fica em `papeis` da tabela, onde ficavam os papéis escolhidos; um
papel antigo (como "categoria") continua valendo.

A escolha vale mais que o resto: "Número (soma)" soma mesmo numa tabela em que
cada linha é uma pessoa ou coisa, e "Dinheiro (R$)" põe o R$ mesmo quando o
arquivo perdeu o símbolo na exportação.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Natureza:
    nome: str
    papel: str
    agregacao: str | None = None   # só para números
    unidade: str | None = None


NATUREZAS = {
    "dinheiro": Natureza("Dinheiro (R$)", "metrica", "soma", "BRL"),
    "soma": Natureza("Número (soma)", "metrica", "soma"),
    "media": Natureza("Número (média)", "metrica", "media"),
    "percentual": Natureza("Percentual", "metrica", "media"),
    "data": Natureza("Data", "data"),
    "codigo": Natureza("Código ou ID", "id"),
    "grupo": Natureza("Grupo", "categoria"),
    "sim_nao": Natureza("Sim/não", "indicador"),
    "texto": Natureza("Texto livre", "texto"),
    "ignorar": Natureza("Ignorar", "ignorar"),
}

PAPEIS_ANTIGOS = {"metrica", "categoria", "data", "id", "indicador", "texto", "ignorar"}
DO_PAPEL = {"data": "data", "id": "codigo", "categoria": "grupo", "indicador": "sim_nao",
            "texto": "texto", "ignorar": "ignorar"}


def papel_de(escolha: str | None) -> str | None:
    """O papel de uma escolha: natureza nova ou papel antigo."""
    if escolha in NATUREZAS:
        return NATUREZAS[escolha].papel
    if escolha in PAPEIS_ANTIGOS:
        return escolha
    return None


def detectada(coluna, unidade: str | None = None) -> str:
    """A natureza que o hub enxerga numa coluna do perfil, já com papel e agregação decididos."""
    if coluna.papel != "metrica":
        return DO_PAPEL.get(coluna.papel, "texto")
    if unidade == "BRL" or coluna.tipo == "moeda":
        return "dinheiro"
    if coluna.tipo == "percentual" or unidade == "%":
        return "percentual"
    return "media" if coluna.agregacao == "media" else "soma"


def aplicar(perfil, escolhas: dict[str, str] | None) -> None:
    """A agregação escolhida vale mais que a detectada, e a coluna fica marcada para o grão não trocar."""
    for coluna in perfil.colunas:
        natureza = NATUREZAS.get((escolhas or {}).get(coluna.nome))
        if natureza and natureza.agregacao and coluna.papel == "metrica":
            coluna.agregacao = natureza.agregacao
            coluna.escolhida = True


def anotar(perfil, unidades: dict[str, str] | None = None, escolhas: dict[str, str] | None = None) -> None:
    """Cada coluna do perfil leva a natureza que vale: a escolhida ou a detectada."""
    for coluna in perfil.colunas:
        escolha = (escolhas or {}).get(coluna.nome)
        coluna.natureza = escolha if escolha in NATUREZAS else detectada(coluna, (unidades or {}).get(coluna.nome))


def unidades(da_receita: dict[str, str], escolhas: dict[str, str] | None) -> dict[str, str]:
    """As unidades da receita, corrigidas pelo que o usuário disse: dinheiro ganha R$, o resto perde."""
    resultado = dict(da_receita)
    for coluna, escolha in (escolhas or {}).items():
        natureza = NATUREZAS.get(escolha)
        if not natureza:
            continue
        if natureza.unidade:
            resultado[coluna] = natureza.unidade
        elif resultado.get(coluna) == "BRL":
            resultado.pop(coluna)
    return resultado
