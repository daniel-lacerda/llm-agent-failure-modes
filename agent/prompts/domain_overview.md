O banco MySQL operacional da [Plataforma] tem 2 schemas que você pode consultar:

- **`plataforma`** (~207 tabelas) — schema principal do app: cadastros, vendas, comunicações, integrações.
- **`workflow`** (~26 tabelas) — motor de fluxos automatizados: templates de workflow, steps, triggers, regras, segmentos.

**Convenções:**

- Tabelas em PascalCase, colunas em camelCase, schemas em lowercase.
- IDs são quase sempre UUID (tipo `char(36)`).
- A maioria das tabelas operacionais tem colunas `companyId` (vínculo com a empresa-cliente da [Plataforma]), `createdAt`/`updatedAt` (auditoria) e `deletedAt` (soft delete; `IS NULL` indica registro vivo).

Use `list_database_structure()` para se orientar antes de explorar tabelas específicas. As 233 tabelas vêm agrupadas por domínio funcional, com nomes qualificados como `schema.Tabela`.
