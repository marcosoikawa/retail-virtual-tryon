# Logo do cliente

Coloque o logo do cliente em `customizations/`, na raiz do projeto, com o nome
`logo.svg`, `logo.png`, `logo.jpg` ou `logo.webp`.
Essa pasta tem prioridade sobre os arquivos deste diretório.
**Altura recomendada: 64px, fundo transparente.**

## Ordem de busca

A aplicação procura o logo a cada carregamento da página e usa o **primeiro que existir**:

1. `customizations/logo.svg`
2. `customizations/logo.png`
3. `customizations/logo.jpg`
4. `customizations/logo.webp`
5. `static/img/logo.svg`
6. `static/img/logo.png`
7. `static/img/logo.jpg`
8. `static/img/logo.webp`

Se nenhum arquivo existir, o header exibe um wordmark textual elegante com o valor de
`BRAND_NAME` — a página continua íntegra, sem imagem quebrada.

## Recomendações

- Prefira SVG com traços em cor sólida; o logo é renderizado sobre fundo claro **e** escuro.
- Evite margens internas grandes: o header já aplica o espaçamento.
- Largura máxima renderizada: 200px (o excesso é ajustado com `object-fit: contain`).
- Ajuste `BRAND_NAME` e `BRAND_ACCENT_COLOR` no `.env` para casar com a identidade visual.

> Os logos deste diretório continuam funcionando como alternativa quando
> nenhum logo existir em `customizations/`.
