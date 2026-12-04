# Personas

## Perspetivas disponíveis no `aes-game brainstorm`

O brainstorm roda 8 perspetivas (personas) sobre um conceito de jogo:

| Persona | Foco |
|---------|------|
| Player | Diversão, desafio, flow, replayabilidade, "juice" |
| Educator | Objetivos de aprendizagem, scaffolding, avaliação, transferência |
| Parent | Adequação etária, segurança, controlo parental, valor educativo |
| Developer | Viabilidade técnica, arquitetura, manutenibilidade, escopo |
| Accessibility | Acessibilidade, WCAG AA, navegação por teclado, ecrã leitor |
| Narrative | História, personagens, arcos narrativos, escolhas e consequências |
| Systems | Economia, progressão, recursos, equilíbrio de sistemas |
| Child | Perspetiva da criança: simplicidade, clareza, diversão imediata |

## Conteúdo deste ficheiro

Os insights listados abaixo são **amostra de output do `brainstorm`** (placeholder), não decisões de design de nenhum jogo específico. Eles são gerados dinamicamente por `aes-game brainstorm` e gravados em `docs/` do projeto de jogo gerado.

### Player

- Sample insight 1 from player (confidence: 50%)
- Sample insight 2 from player (confidence: 65%)

### Educator

- Sample insight 1 from educator (confidence: 50%)
- Sample insight 2 from educator (confidence: 65%)

### Parent

- Sample insight 1 from parent (confidence: 50%)
- Sample insight 2 from parent (confidence: 65%)

### Developer

- Sample insight 1 from developer (confidence: 50%)
- Sample insight 2 from developer (confidence: 65%)

### Accessibility

- Sample insight 1 from accessibility (confidence: 50%)
- Sample insight 2 from accessibility (confidence: 65%)

### Narrative

- Sample insight 1 from narrative (confidence: 50%)
- Sample insight 2 from narrative (confidence: 65%)

### Systems

- Sample insight 1 from systems (confidence: 50%)
- Sample insight 2 from systems (confidence: 65%)

### Child

- Sample insight 1 from child (confidence: 50%)
- Sample insight 2 from child (confidence: 65%)

## Como usar

```bash
aes-game brainstorm --concept "Seu conceito de jogo" --personas player,accessibility --output ./meu-jogo
```

Os ficheiros `VISION.md`, `REQUIREMENTS.md` e `PERSONAS.md` são (re)escritos no diretório de saída com base na síntese das personas.
