## O que há de novo

**Diga o que é cada coluna.** Na triagem, o campo "O que é" já vem preenchido e você troca só o que estiver errado: Dinheiro (R$), Número (soma), Número (média), Percentual, Data, Código ou ID, Grupo, Sim/não, Texto livre ou Ignorar. Uma escolha decide se a coluna soma, tira a média ou separa em grupos, e se aparece em R$, mesmo quando a exportação do Excel apagou o símbolo.

**Compare e combine arquivos.** Com dois ou mais arquivos, a triagem mostra quais colunas batem, as duplicatas entre eles e dentro de cada um, copia a mesma limpeza de um arquivo para o outro e combina todos numa tabela só, removendo as duplicatas.

**A planilha ficou parecida com o Google Sheets.** Duplo clique no nome renomeia a coluna, arrastar o cabeçalho muda a ordem, o menu ⋮ insere, move e apaga, e o botão "+ Coluna" cria uma coluna sem escrever fórmula (conta, juntar textos, se… então). Também dá para agrupar linhas e marcar todas de uma vez.

**O painel entende o que cada linha representa.** Numa tabela de vendas, os números somam; numa de clientes ou músicas, tiram a média. O hub mostra o motivo e você pode trocar. E dá para montar seus próprios gráficos.

**Correções**
- O total no topo do painel aparecia 10 vezes menor quando ficava entre 10 mil e 1 milhão (R$ 606 mil aparecia como "60,62 mil").
- Valores em R$ exportados do Excel eram lidos como texto e ficavam de fora das contas.

O Tabula rasa também roda direto no navegador, sem instalar nada: https://gabriellduarte-hash.github.io/datahub/

## Como abrir

Baixe o arquivo do seu sistema, descompacte e abra. O hub sobe no seu computador e abre no navegador; **os seus arquivos não saem da sua máquina**. Para encerrar, feche a janela do terminal que abriu junto.

| Sistema | Arquivo | Na primeira vez |
|---|---|---|
| Windows 10 ou 11 | `tabula-rasa-windows-x64.zip` | O Windows avisa que o app não é reconhecido: clique em **Mais informações → Executar assim mesmo**. |
| macOS (Apple Silicon) | `tabula-rasa-macos-arm64.zip` | Clique com o botão direito no `tabula-rasa` → **Abrir** → **Abrir**. Se não aparecer, vá em Ajustes do Sistema → Privacidade e Segurança → **Abrir Mesmo Assim**. |
| Linux | `tabula-rasa-linux-x64.zip` | No terminal: `chmod +x tabula-rasa && ./tabula-rasa`. |

O aviso aparece porque o executável não tem assinatura paga de desenvolvedor. O código que o gera está neste repositório e o executável é montado pelo GitHub Actions, à vista no histórico de execuções.
