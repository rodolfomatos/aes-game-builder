# T025 — Transformar o AES Game Builder em uma skill instalável do OpenCode

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-05
- **Mode:** AES-standard
- **Depends on:** T010 (repositório publicado), T011 (documentação alinhada)

## Objective
Criar a infraestrutura necessária para que o AES Game Builder seja instalado como uma skill do OpenCode, permitindo que outros usuários usem o `aes-game` como uma skill dentro do ecossistema OpenCode.

## Phase 0 — Reconnaissance
- O repositório **não contém** arquivos de skill do OpenCode (não há `SKILL.md`, `triggers.yaml`, `skill.yaml`, etc.)
- O projeto é um pacote Python instalável via `pip install -e ".[dev]"`
- O `.opencode/config.json` já existe com configuração MCP para filesystem, playwright e godot
- A documentação existente (README, QUALITY_GATES, etc.) pode ser reaproveitada para a skill

## Phase 1 — Hostile Analysis
- **Risco:** Criar uma skill sem entender o formato esperado pelo OpenCode pode resultar em algo não utilizável. Mitigação: pesquisar o formato oficial de skills do OpenCode antes de criar os arquivos.
- **Risco:** A skill pode expor funcionalidades que dependem de ambiente específico (Godot, Playwright instalados). Mitigação: documentar pré-requisitos claramente na SKILL.md.
- **Risco:** A versão do projeto ainda está em desenvolvimento (v0.1.0, muitos placeholders). Mitigação: marcar a skill como "experimental/pré-v1" na SKILL.md.

## Phase 2 — Plan
1. Criar `SKILL.md` na raiz do repositório com:
   - Nome, descrição, versão da skill
   - Pré-requisitos (Python, Godot, Playwright)
   - Como instalar e usar
   - Lista de comandos disponíveis (init, brainstorm, assets, graph, test, build, verify)
   - Exemplos de uso
2. Criar `triggers.yaml` com gatilhos para ativar a skill (ex: "criar jogo Godot", "brainstorm conceito", "validar grafo Mermaid")
3. Criar `skill.yaml` ou `skill.yml` com metadados da skill
4. Atualizar `README.md` com instruções de instalação como skill
5. Adicionar testes para validar que a skill é reconhecida corretamente
6. `make lint`, `make format-check`, `make type-check` verdes
7. Commit e push para `origin/master`

## Acceptance Criteria
- [ ] `SKILL.md` existe na raiz do repositório com documentação completa
- [ ] `triggers.yaml` existe com gatilhos relevantes
- [ ] `skill.yaml` ou `skill.yml` existe com metadados da skill
- [ ] `README.md` atualizado com instruções de instalação como skill
- [ ] `make lint`, `make format-check`, `make type-check` verdes
- [ ] Commit e push para `origin/master`

## Falsifier
A skill não é reconhecida pelo OpenCode como uma skill instalável.

## Risks
- Baixo: alterações são apenas de documentação e arquivos de configuração, não afetam o código-fonte existente
- Baixo: o formato de skill do OpenCode pode mudar no futuro, mas a documentação pode ser atualizada

## Follow-up
Após criar a skill, considerar publicar no registro oficial de skills do OpenCode (se existir).