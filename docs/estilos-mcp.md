# Contrato MCP → Style Pack

Um servidor MCP de estilo pode ter qualquer conjunto de ferramentas. O
adaptador específico daquele servidor deve normalizar a resposta para um JSON
com este formato:

```json
{
  "schema": 1,
  "style_id": "minha-marca",
  "files": [
    {
      "path": "style.yaml",
      "text": "schema: 1\nid: minha-marca\n..."
    },
    {
      "path": "theme.css",
      "text": ":root { --brand: #123456; }"
    },
    {
      "path": "assets/logo.png",
      "base64": "iVBORw0KGgo..."
    }
  ],
  "source": {
    "server": "nome-do-servidor-mcp",
    "revision": "versao-ou-hash-opcional"
  }
}
```

## Responsabilidades do adaptador

1. descobrir as ferramentas ou resources oferecidos pelo MCP;
2. obter tokens, CSS, assets e catálogo de widgets;
3. traduzir nomes específicos do fornecedor para o contrato do style pack;
4. produzir o bundle JSON;
5. registrar a revisão de origem quando o servidor a fornecer.

## Responsabilidades do motor

`lousa.py estilo mcp`:

- bloqueia caminhos absolutos e `..`;
- limita quantidade e tamanho de arquivos;
- valida `style.yaml`, `widgets.yaml` e `theme.css`;
- instala em `estilos/_instalados/<style_id>/`.

`build.py` usa apenas o resultado local. Assim autenticação, disponibilidade e
mudanças do MCP não afetam uma apresentação já sincronizada.

## Ícones não fazem parte do bundle

O style pack não precisa transportar catálogos de logos. Tokens como
`:tech[postgresql]` e `:icon[material-symbols:database]` são resolvidos pelo
motor somente quando aparecem no deck, usando os endpoints autorizados em
`icon-providers.yaml`. O SVG remoto é incorporado no HTML e não é salvo no
repositório nem no style pack.

O estilo controla apenas sua apresentação pelas classes `.remote-icon`,
`.remote-icon--tech` e `.remote-icon--icon`. Isso mantém a capacidade de ícones
independente de Carbon, Material ou qualquer outro MCP de estilo.

## Por que não chamar qualquer MCP diretamente

Dois MCPs de design podem expor operações incompatíveis — por exemplo,
`docs_search`, `get_tokens`, `export_theme` ou apenas resources. MCP define
como listar e chamar essas operações; não define o significado de “cor de
marca”, “widget de capa” ou “rodapé”. O adaptador é a camada pequena que resolve
essa diferença sem colocá-la dentro do motor.
