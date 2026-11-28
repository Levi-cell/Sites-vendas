# Mesa de Amora · Precificação de receitas

O [gerador](gerar.mjs) cria o modelo de demonstração em Excel com quatro abas: Preços, Ajustes, Fichas e Insumos. Os exemplos de brigadeiro, beijinho e bolo de fubá usam valores fictícios.

Abra o PowerShell nesta pasta. O gerador usa Node.js e `@oai/artifact-tool`, incluídos no runtime local do Codex. Na primeira execução em uma nova cópia do projeto, conecte as dependências à pasta da empresa:

```powershell
$runtime = Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\node'
if (-not (Test-Path -LiteralPath 'node_modules')) {
    New-Item -ItemType Junction -Path 'node_modules' -Target (Join-Path $runtime 'node_modules') | Out-Null
}
& (Join-Path $runtime 'bin\node.exe') .\gerar.mjs
```

O comando calcula e confere os exemplos antes de gravar `privado/Precificacao de receitas.xlsx`. As prévias para revisão ficam em `privado/conferencia/`. Para preservar uma versão já preenchida, gere a demonstração em outra pasta com `gerar.mjs .\privado\demonstracao`. Entregue a planilha combinada com a empresa por um canal privado.
