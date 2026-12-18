# Projetos

Repositório de gestão de obras: projetos, orçamentos, cronogramas, medições, diários e relatórios.

## Como iniciar uma nova obra
```bash
cp -r obras/_MODELO_OBRA "obras/2026_cliente_descricao"
```
Depois preencha `00_ficha_da_obra.md` dentro da pasta nova.

## Estrutura
| Pasta | Conteúdo |
|---|---|
| `obras/_MODELO_OBRA/` | Esqueleto padrão de uma obra |
| `templates/` | Modelos: orçamento, diário, relatório semanal, ata, medição |
| `referencias/` | Normas e bases de preço (SINAPI, TCPO etc.) |
| `CLAUDE.md` | Instruções de contexto para o assistente |
