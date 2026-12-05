"use client";

import { useState } from "react";
import { Janela } from "@/components/Janela";
import { fmtInteiro } from "@/lib/formato";
import type { Natureza, Perfil, PerfilColuna, Tabela } from "@/lib/tipos";

/* O que é a coluna (engine/natureza.py): cada opção decide o papel, se soma ou tira a média e se é R$. */
const NATUREZAS: { valor: Natureza; nome: string; dica: string }[] = [
  { valor: "dinheiro", nome: "Dinheiro (R$)", dica: "valor, preço, faturamento: soma e aparece em R$" },
  { valor: "soma", nome: "Número (soma)", dica: "quantidade, total, minutos: o total é a soma" },
  { valor: "media", nome: "Número (média)", dica: "idade, nota, preço unitário: somar não diz nada" },
  { valor: "percentual", nome: "Percentual", dica: "taxa, desconto em %: tira a média" },
  { valor: "data", nome: "Data", dica: "dia, mês ou ano: vira o eixo do tempo" },
  { valor: "codigo", nome: "Código ou ID", dica: "pedido, nota fiscal, SKU: identifica, não soma nem agrupa" },
  { valor: "grupo", nome: "Grupo", dica: "marca, região, status: separa os números em grupos" },
  { valor: "sim_nao", nome: "Sim/não", dica: "cancelou, ativo: vira uma taxa" },
  { valor: "texto", nome: "Texto livre", dica: "descrição, comentário: só para ler" },
  { valor: "ignorar", nome: "Ignorar", dica: "fica de fora dos gráficos e insights" },
];
const NOME_NATUREZA = Object.fromEntries(NATUREZAS.map((n) => [n.valor, n.nome])) as Record<Natureza, string>;
/* Sessões antigas guardavam o papel; o papel diz a natureza, menos "métrica", que depende da coluna. */
const DO_PAPEL: Record<string, Natureza> = { categoria: "grupo", id: "codigo", indicador: "sim_nao", data: "data", texto: "texto", ignorar: "ignorar" };
const LIDO_COMO: Record<string, string> = {
  inteiro: "número inteiro", decimal: "número decimal", moeda: "R$", percentual: "%", data: "data", booleano: "sim/não", texto: "texto",
};

function detectada(coluna: PerfilColuna): Natureza {
  if (coluna.natureza) return coluna.natureza;
  if (coluna.papel !== "metrica") return DO_PAPEL[coluna.papel] ?? "texto";
  if (coluna.tipo === "moeda") return "dinheiro";
  if (coluna.tipo === "percentual") return "percentual";
  return coluna.agregacao === "media" ? "media" : "soma";
}

function escolhida(escolha: string | undefined, coluna: PerfilColuna): Natureza | null {
  if (!escolha) return null;
  if (NOME_NATUREZA[escolha as Natureza]) return escolha as Natureza;
  if (escolha === "metrica") return coluna.papel === "metrica" ? detectada(coluna) : "soma";
  return DO_PAPEL[escolha] ?? null;
}

function situacoes(coluna: PerfilColuna): { texto: string; forte?: boolean }[] {
  const lista: { texto: string; forte?: boolean }[] = [];
  if (coluna.vazio === "vazia") lista.push({ texto: "vazia", forte: true });
  if (coluna.vazio === "constante") lista.push({ texto: "um valor só", forte: true });
  if (coluna.vazio === "quase_vazia") lista.push({ texto: "quase vazia" });
  if (coluna.vazios_disfarcados) lista.push({ texto: `${fmtInteiro(coluna.vazios_disfarcados)} disfarçados` });
  if (coluna.com_espacos) lista.push({ texto: `${fmtInteiro(coluna.com_espacos)} com espaços` });
  if (coluna.misto) lista.push({ texto: "formatos misturados" });
  return lista;
}

function BarraVazios({ fracao }: { fracao: number }) {
  return (
    <div className="vazios">
      <span className="vazios-faixa">
        <span className={`vazios-valor${fracao >= 1 ? " cheio" : ""}`} style={{ width: `${fracao * 100}%` }} />
      </span>
      <span>{Math.round(fracao * 100)}%</span>
    </div>
  );
}

type Props = {
  tabela: Tabela;
  ocupado: boolean;
  aoTrocarNatureza: (coluna: string, natureza: Natureza | null) => void;
};

export function BlocoPerfil({ tabela, ocupado, aoTrocarNatureza }: Props) {
  const temLimpo = Boolean(tabela.perfil_limpo);
  const [vendo, setVendo] = useState<"antes" | "depois">(temLimpo ? "depois" : "antes");
  const perfil = (vendo === "depois" && tabela.perfil_limpo ? tabela.perfil_limpo : tabela.perfil) as Perfil;
  const validas = perfil.linhas - perfil.linhas_vazias;
  const comProblema = perfil.colunas.filter((c) => situacoes(c).length).length;

  return (
    <>
      <Janela titulo="Perfil dos dados">
        <dl className="numeros">
          <div className="numero"><dt>Linhas</dt><dd>{fmtInteiro(perfil.linhas)}</dd></div>
          <div className="numero"><dt>Colunas</dt><dd>{fmtInteiro(perfil.colunas.length)}</dd></div>
          <div className="numero"><dt>Linhas vazias</dt><dd>{fmtInteiro(perfil.linhas_vazias)}</dd></div>
          <div className="numero"><dt>Duplicadas</dt><dd>{fmtInteiro(perfil.linhas_duplicadas)}</dd></div>
          <div className="numero"><dt>Colunas a revisar</dt><dd>{fmtInteiro(comProblema)}</dd></div>
        </dl>
        {temLimpo ? (
          <div className="acoes">
            <button type="button" className={`botao pequeno${vendo === "antes" ? " principal" : ""}`} onClick={() => setVendo("antes")}>Antes da normalização</button>
            <button type="button" className={`botao pequeno${vendo === "depois" ? " principal" : ""}`} onClick={() => setVendo("depois")}>Depois da normalização</button>
          </div>
        ) : null}
        <p className="texto-suave">
          Em "O que é", o hub já disse o que achou de cada coluna. Troque só o que estiver errado: isso decide se a coluna
          soma, tira a média, separa em grupos ou fica de fora, e se os valores aparecem em R$.
        </p>
      </Janela>

      <Janela titulo="Colunas" semFolga>
        <div className="rolagem">
          <table className="tabela">
            <thead>
              <tr>
                <th scope="col">Coluna</th>
                <th scope="col">O que é</th>
                <th scope="col">Lido como</th>
                <th scope="col">Vazios</th>
                <th scope="col">Distintos</th>
                <th scope="col">Situação</th>
                <th scope="col">Exemplos</th>
              </tr>
            </thead>
            <tbody>
              {perfil.colunas.map((coluna) => (
                <tr key={coluna.nome}>
                  <td><strong>{coluna.nome}</strong></td>
                  <td>
                    <CampoNatureza coluna={coluna} escolha={escolhida(tabela.papeis[coluna.nome], coluna)} ocupado={ocupado}
                                   aoTrocar={(natureza) => aoTrocarNatureza(coluna.nome, natureza)} />
                  </td>
                  <td className="texto-suave">{LIDO_COMO[coluna.tipo] ?? coluna.tipo}</td>
                  <td><BarraVazios fracao={validas ? coluna.nulos / validas : 0} /></td>
                  <td>{fmtInteiro(coluna.distintos)}</td>
                  <td>
                    <div className="marcas">
                      {situacoes(coluna).map((item) => (
                        <span key={item.texto} className={`marca${item.forte ? " forte" : ""}`}>{item.texto}</span>
                      ))}
                    </div>
                  </td>
                  <td className="curta" title={coluna.exemplos.join(" · ")}>{coluna.exemplos.join(" · ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Janela>
    </>
  );
}

type PropsCampo = {
  coluna: PerfilColuna;
  escolha: Natureza | null;
  ocupado: boolean;
  aoTrocar: (natureza: Natureza | null) => void;
};

const NUMEROS = new Set(["inteiro", "decimal", "moeda", "percentual"]);

/* Marcar número ou data numa coluna lida como texto não converte os valores: avisa em vez de falhar calado. */
function semConversao(natureza: Natureza, coluna: PerfilColuna): string | null {
  if (["dinheiro", "soma", "media", "percentual"].includes(natureza) && !NUMEROS.has(coluna.tipo)) {
    return "O hub leu esta coluna como texto: ela não entra nas contas. Os valores precisam estar escritos como número.";
  }
  if (natureza === "data" && coluna.tipo !== "data" && coluna.tipo !== "inteiro") {
    return "O hub leu esta coluna como texto: ela não vira eixo do tempo. As datas precisam estar num formato que ele reconheça.";
  }
  return null;
}

/* A escolha do usuário vale mais que a detectada; o ↺ apaga a escolha e volta ao que o hub detectar. */
function CampoNatureza({ coluna, escolha, ocupado, aoTrocar }: PropsCampo) {
  const valor = escolha ?? detectada(coluna);
  const aviso = escolha ? semConversao(escolha, coluna) : null;
  return (
    <div className={`natureza${escolha ? " escolhida" : ""}`}>
      <select id={`natureza-${coluna.posicao}`} aria-label={`O que é ${coluna.nome}`} className="campo" disabled={ocupado}
              value={valor} title={NATUREZAS.find((n) => n.valor === valor)?.dica}
              onChange={(evento) => aoTrocar(evento.target.value as Natureza)}>
        {NATUREZAS.map((n) => <option key={n.valor} value={n.valor}>{n.nome}</option>)}
      </select>
      {aviso ? <span className="aviso-natureza" role="img" aria-label={aviso} title={aviso}>!</span> : null}
      {escolha ? (
        <button type="button" className="voltar-detectado" disabled={ocupado} onClick={() => aoTrocar(null)}
                title="Escolhido por você. Clique para voltar ao que o hub detectar"
                aria-label={`Apagar a escolha de ${coluna.nome} e voltar ao que o hub detectar`}>
          ↺
        </button>
      ) : null}
    </div>
  );
}
