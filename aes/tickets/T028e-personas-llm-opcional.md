# T028e — Personas LLM real opcional (flag --llm, fallback heurísticas)

- **Status:** Done
- **Evidence:** `aes-game brainstorm --llm` sem API key → avisa e usa heurísticas; com chave → usa LLM; falha → fallback silencioso; saída idêntica entre modos
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-07
- **Mode:** AES-standard
- **Depends on:** T028d
- **Closes:** T005

## Objective
Adicionar suporte opcional a LLM real nas personas via flag `--llm`, com fallback às heurísticas determinísticas actuais. Fecha T005 ("Add command-level tests ... LLM real nas personas").

## Phase 0 — Reconnaissance
- `commands/brainstorm.py` usa `_invoke_persona` que gera output determinístico (heurísticas)
- `personas/registry.py` tem 8 definições de persona com `prompt_template`
- Nenhuma configuração de LLM existe (sem API keys, providers, models)
- T005 pede "integração LLM real nas personas (placeholder output)"

## Phase 1 — Hostile Analysis
- **Risco:** LLM introduz não-determinismo, latência, custos, falhas de rede. Mitigação: flag opt-in (`--llm`), timeout curto, fallback silencioso.
- **Risco:** API keys em código/ambiente. Mitigação: apenas variáveis de ambiente (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`), nunca hardcoded.
- **Risco:** Output não-estruturado do LLM quebra o parsing. Mitigação: prompt pede JSON estrito; validação Pydantic; fallback em erro.
- **Risco:** Custo de tokens. Mitigação: `max_tokens` configurável, default conservador.

## Phase 2 — Plan
1. Novo módulo `aes_game/llm.py`: cliente genérico (OpenAI, Anthropic, local via Ollama) com interface comum
2. `commands/brainstorm.py`: nova opção `--llm` + `--llm-provider` + `--llm-model`; se activa, usa LLM; senão heurísticas
3. `_invoke_persona`: se LLM activado, envia prompt e faz parse JSON → `PersonaResult`; em falha, loga aviso e cai nas heurísticas
4. Configuração via env vars: `AES_LLM_PROVIDER` (openai/anthropic/ollama), `AES_LLM_MODEL`, `AES_LLM_API_KEY`
5. Testes: mock LLM para testar integração sem rede; teste de fallback
6. `make check` verde; commit + push

## Acceptance Criteria
- [ ] `aes-game brainstorm --llm` (sem API key) → avisa e usa heurísticas
- [ ] `aes-game brainstorm --llm --llm-provider openai` (com API key válida) → usa LLM
- [ ] Falha de LLM (timeout, parse error, rate limit) → fallback silencioso para heurísticas
- [ ] Output estruturado (`PersonaResult`) idêntico entre LLM e heurísticas
- [ ] `make lint`, `make format-check`, `make type-check`, `make test` verdes
- [ ] Commit e push

## Falsifier
Se `aes-game brainstorm --llm` sem `OPENAI_API_KEY` definido **não** cair nas heurísticas e **não** reportar aviso, a implementação falhou.
