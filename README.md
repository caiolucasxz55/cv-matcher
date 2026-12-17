# CV Matcher

Ferramenta de otimização de currículo **baseada em evidências**: analisa a descrição de uma vaga, compara com um currículo base fixo e adapta a ênfase — **sem inventar experiência**.

> Não é um gerador de currículo. O texto do currículo é montado por código determinístico a partir do currículo base; a IA atua apenas como **analista da vaga** — a adaptação, a ordenação e a validação do currículo são 100% determinísticas.

---

## Arquitetura

```
frontend/   Next.js + TypeScript + React + Tailwind CSS   (UI)
backend/    Python + FastAPI                              (toda a lógica de domínio)
```
a
### Fluxo

O CV Matcher **não gera currículo o tempo todo**. A função principal é diagnóstica; a geração fica atrás de um botão — e antes dela, a pessoa confirma o que o sistema não pode assumir sozinho.

```
 VAGA -> ANALISE (POST /api/analyze) -> MATCH
                                          |
                     perguntas de gap: "a vaga pede X, voce tem?"
                     [Sim] [Nao] [Nao tenho certeza]  (POST /api/analyze de novo, com confirmations)
                                          |
                              [ Criar as 3 versoes ]  (POST /api/versions)
                                          v
        +------------+  +-----------------+  +----------------------+
        |  Balanced  |  |  ATS / Keyword  |  |  Experience / Impact |
        | (A)        |  |  Focus (B)      |  |  Focus (C)           |
        +------------+  +-----------------+  +----------------------+
                                          |
                     COMPARACAO (score/ATS por versao) -> RECOMENDACAO
                                          |
                        preview (igual ao layout do PDF) -> aprovar -> PDF
```

### Confirmação de gaps (nunca assumir, sempre perguntar)

Se a vaga pede algo que o currículo base não evidencia, o sistema **não** decide sozinho que é um gap: ele pergunta (`app/job/confirmations.py`).

- **Sim, tenho experiência** — a pessoa pode informar onde/como adquiriu; o termo passa a valer no matching **desta análise** e pode aparecer na versão adaptada, fundido na categoria de habilidades já existente correspondente (ex.: Kubernetes entra em "Cloud / DevOps") — nunca numa categoria à parte ou com qualquer marcação visível de "confirmado". O currículo base nunca é alterado por uma confirmação.
- **Não tenho experiência** — vira gap de verdade. Nunca entra no currículo.
- **Não tenho certeza** — fica como requisito não confirmado. Nunca entra no currículo, mas não é tratado como um "não" definitivo.

### O que muda e o que nunca muda

| Imutável | Variável conforme a vaga/estratégia |
| --- | --- |
| Links, dados pessoais | Resumo profissional |
| Texto literal de cada bullet | Ordem das habilidades |
| Projetos, formação, cursos, idiomas | Ordem dos bullets |
| Cargo do cabeçalho | Habilidades confirmadas pela pessoa, fundidas na categoria correspondente (só se houver confirmações) |
| **Todas** as stacks originais (nada é omitido) | |

### As 3 versões (regra 9 — sempre exatamente estas três)

| Versão | Estratégia | O que muda de fato |
| --- | --- | --- |
| **A — Balanced** | `balanced` | Comportamento padrão: reordenação por relevância, sem reforço artificial em nenhuma direção. |
| **B — ATS / Keyword Focus** | `ats_focus` | Pondera mais forte os termos que são requisito obrigatório/keyword de ATS da vaga; escolhe a redação de resumo com maior cobertura literal dessas palavras-chave. |
| **C — Experience / Impact Focus** | `experience_focus` | Pondera mais forte termos com evidência **profissional** (não só declarada); tende a escolher a redação mais concreta do arquétipo (a variante "com ênfase em entrega/infra/ponta-a-ponta"). |

Nenhuma estratégia remove ou inventa conteúdo — todas partilham o mesmo currículo base e o mesmo `EvidenceIndex`; a diferença é peso de relevância e qual redação (já aprovada) é escolhida. Cada versão carrega seu próprio `ValidationResult` (score composto, ATS, alinhamento com a vaga, gaps) — é esse número que alimenta a recomendação automática (regra 10, `_recommend_best_variant` em `app/pipeline.py`), nunca um valor forçado.

### Arquétipos

O sistema detecta o perfil da vaga e oferece redações escritas à mão para ele:

| Arquétipo | Evidência profissional no currículo base |
| --- | --- |
| Frontend | Frontend, React, Next.js, TypeScript, UI/UX, Usabilidade |
| Backend | Backend, Python, FastAPI, REST APIs, Segurança, Performance |
| Full Stack | as duas listas acima |
| DevOps / Cloud | Azure, AWS, Docker, CI/CD, Self-hosting, DevOps |
| IA / ML | RAG, LLMs, Chatbots, Machine Learning, Eye Tracking |

Não existe arquétipo de **Dados**: PostgreSQL, MySQL, MongoDB e Oracle SQL aparecem apenas como habilidade declarada, nunca num bullet de experiência — um resumo de perfil de dados prometeria o que a experiência não sustenta.

A detecção só pontua sinais que o candidato **tem**: uma vaga só de Kubernetes e Terraform não torna o perfil DevOps mais forte, porque nenhum dos dois existe no currículo base.

### Por que a geração automática nunca inventa experiência

Três barreiras independentes, específicas do fluxo automático de adaptação:

1. **Nada é redigido em tempo de execução.** As redações de arquétipo são texto do autor, declarado em `archetypes.py` — mesmo status dos fragmentos de `summary_template`. A IA não escreve currículo.
2. **O `{techs}` só aceita evidência.** As tecnologias que entram numa redação passam por `index.has_any_evidence()`; sem evidência, ficam de fora.
3. **A IA opera com vocabulário fechado.** Termos fora da taxonomia são descartados em `merge_ai_signals` — a única etapa onde a IA ainda participa (análise da vaga); ela nunca toca a ordenação, a validação nem a redação do currículo adaptado.

Se a vaga pede Kubernetes e o candidato não tem, o sistema reporta
`GAP: Kubernetes não identificado no currículo base` e **não** adiciona automaticamente ao currículo.

**Edição manual é diferente.** A pessoa pode editar habilidades livremente — na tela de Habilidades (`/habilidades`, muda o currículo base) ou ao vivo numa versão específica (tela de revisão, com `POST /api/revalidate`). O **FactualGuard** determinístico continua comparando cada token do currículo com o vocabulário do base e sinalizando o que não tem respaldo, tanto nessas telas quanto em `POST /api/pdf` (via log de auditoria no servidor). Mas essa checagem **não bloqueia mais** a geração do PDF — ela avisa, e quem decide seguir em frente mesmo assim é sempre a pessoa, nunca o sistema automaticamente.

### Currículo versão Gupy

A Gupy (e ATS parecidos) não aceita currículo em PDF direto: a pessoa preenche campos separados — para cada experiência, um texto livre de "Descrição de atividades", e à parte, tags soltas de habilidades. A tela `/gupy` (`POST /api/gupy`) gera os dois blocos já prontos para colar:

- **Descrição de atividades** — um parágrafo (não bullets) por experiência, com a atividade mais aderente à vaga vindo primeiro.
- **Palavras-chave / Habilidades** — todas as habilidades já declaradas no currículo, achatadas numa lista única e ordenadas por relevância para a vaga.

Roda o mesmo pipeline de **análise** do fluxo principal (`run_analysis_pipeline`) — não adapta nada, então o preview interno é sempre o currículo base intacto. A única lógica nova é `backend/app/resume/gupy_format.py`, com duas funções puras e determinísticas:

- `build_activity_paragraph(experience, relevance)` — reordena os bullets de **uma** experiência por relevância (reaproveitando `score_terms` de `app.job.matching`, a mesma lógica de `_reorder_experience` em `app.resume.adapt`) e concatena o texto **literal** deles. Nenhuma frase é reescrita ou criada — a única variação possível é a ordem. Recebe uma experiência por chamada (não a lista inteira) para já funcionar no dia em que houver mais de uma, mesmo a UI hoje só mostrando a única existente (Inoltra-Tech).
- `build_keyword_list(skill_categories, relevance)` — achata as habilidades declaradas numa lista única ordenada por relevância; nenhum termo fora do que já está no currículo entra na lista.

Mesma garantia do resto do sistema: nada é inventado, só reordenado.

### Vagas (`/vagas`)

Aba que busca vagas **presenciais/híbridas na cidade de São Paulo ou remotas aceitando o Brasil** em duas fontes, com buscas pré-definidas ("Dev Júnior", "Dev Júnior (só remoto)", "IA / Dados / Automação Júnior"...), numa lista única e mais recentes primeiro. Cada vaga é pontuada contra o currículo base, e "Gerar CV para esta vaga" leva a descrição para o fluxo normal (`/`), já preenchida.

- **Fontes:** Greenhouse (API pública por empresa) e InHire (endpoint JSON público das páginas de carreira; detalhes de como foi descoberto no topo de `app/jobs_feed/collectors/inhire.py`). Um adapter por fonte, com a mesma interface (`fetch_jobs(company)`).
- **Config editável, versionada:** empresas por fonte em `backend/app/jobs_feed/config/companies.json` e buscas em `backend/app/jobs_feed/config/presets.json`. Adicionar empresa ou busca é só editar o JSON (no Docker, `docker compose up -d --build`).
- **Filtro de local** (`app/jobs_feed/brazil.py`): vaga presencial/híbrida (ou sem modalidade conhecida) só fica se a cidade for São Paulo ("Campinas, São Paulo, Brasil" é o estado e sai; para aceitar a Grande SP, edite `ONSITE_CITIES`). Vaga remota fica se o local cita Brasil, uma cidade/UF brasileira ou LATAM; se é aberta a qualquer país ou às Américas ("Worldwide", "Anywhere", "Global", "Americas") sem citar outro país; ou se não cita país e a empresa está marcada `brazil_company: true`.
- **Sem vagas exclusivas** (`app/jobs_feed/exclusive.py`): vagas exclusivas ou afirmativas para mulheres ou para PcD saem — pelo título ou pela frase da descrição que restringe a vaga (frases institucionais de diversidade não contam).
- **Presets** (`app/jobs_feed/presets.py`): `include_any`, `level_terms`, `exclude_any` e `remote_only`, sempre sobre o título sem acento e em minúsculas. O checkbox "Incluir vagas sem nível no título" aceita títulos sem nenhum termo de nível (desde que não caiam no `exclude_any`).
- Deduplicação por URL. Cache **em memória** por empresa, de 6h ("Atualizar" ignora); no máximo 4 requisições simultâneas, timeout de 15s. Uma empresa fora do ar não derruba a busca: aparece no resumo como falha.
- **Score reaproveita o motor de match já existente** do CV Matcher (`app.job.analyze` + `app.job.matching`).
- **Melhores matches:** aba sem palavra-chave (com filtro "Só remotas") — pega todas as vagas de tecnologia (júnior ou sem nível; sênior/pleno saem) que passam no filtro de local e ordena pelo match com o currículo base. Score mínimo em `presets.json` (`best_match.min_score`, padrão 60); na tela dá para subir o corte.
- **Candidatadas:** lista as vagas marcadas como candidatadas (na lista ou no quadro da vaga que aparece ao gerar o CV), com link para a vaga original.
- Ações da pessoa (salvar/descartar/marcar candidatada) persistem em `backend/data/job_actions.json`: a ação, a data e uma ficha mínima da vaga (título, empresa, local, link) para a aba Candidatadas — **nunca a descrição da vaga**. Pelo mesmo motivo o cache de vagas fica só em memória.

### Currículo em outro idioma (pt-br, en, es)

Um seletor na tela principal e no "CV Matcher Novo" (padrão **pt-br**) gera o currículo inteiro — resumo, experiência, projetos, formação, habilidades, cursos, idiomas — em inglês ou espanhol. Útil para vagas escritas em inglês ou espanhol: o currículo sai no mesmo idioma da vaga.

**Mesma garantia do resto do sistema, não uma exceção**: tradução é **texto do autor, escrito à mão e pré-aprovado** — nunca gerada por IA em tempo de execução. `backend/app/resume/base_resume_en.py` e `base_resume_es.py` são traduções manuais completas do currículo base (`base_resume.py`), com os **mesmos `id`s e os mesmos `terms` canônicos** — só o texto ao redor muda. Cada um carrega seu próprio `Resume.locale`, e o resto do sistema lê esse campo para se comportar corretamente, sem precisar saber o idioma por fora:

- O adaptador (`app/resume/adapt.py`) escolhe os conectores certos do resumo recomposto ("Experience with" / "Experiencia en" / "Experiência em") a partir de `app/resume/locale.py` — texto do autor, mesmo status de `summary_template`.
- O `FactualGuard` audita cada idioma contra o **vocabulário do próprio idioma** — um currículo em inglês nunca é comparado contra o vocabulário em português.
- O PDF e a pré-visualização usam os títulos de seção certos ("Professional Summary" / "Resumen profesional" / "Resumo profissional") e o nome do arquivo muda (`resume-caio-...pdf` / `curriculum-caio-...pdf` / `curriculo-caio-...pdf`).

**Limitações conhecidas desta primeira versão:**
- As redações de arquétipo (`archetypes.py`, usadas para variar o tom do resumo nas 3 estratégias) só existem em pt-br — em inglês/espanhol, o resumo sempre vem do recompositor dinâmico (`build_adapted_summary`), nunca mistura idioma, só com menos variações de redação disponíveis.
- Habilidades adicionadas via `/habilidades` são **compartilhadas entre os 3 idiomas e nunca traduzidas automaticamente** — aparecem com o texto exato digitado, em qualquer idioma de saída.

## Como rodar

### Backend (FastAPI)

```bash
cd backend
python -m venv .venv && .venv/Scripts/activate   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # opcional: preencha AI_API_KEY
uvicorn app.main:app --reload --port 8000
```

Docs interativas: <http://localhost:8000/docs>

### Frontend (Next.js)

```bash
cd frontend
npm install
cp .env.example .env.local  # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Aplicação: <http://localhost:3000>

### Docker

Sobe backend e frontend juntos, em portas alternativas (8001 e 3001) para não colidir com serviços já rodando nas portas padrão (8000/3000):

```bash
cp .env.example .env   # opcional: preencha AI_API_KEY
docker compose up --build
```

- Backend: <http://localhost:8001> (docs em `/docs`)
- Frontend: <http://localhost:3001>

Para mudar as portas expostas, edite `docker-compose.yml` (`ports:` de cada serviço) — lembrando de atualizar também `CORS_ORIGINS` do backend e o `NEXT_PUBLIC_API_URL` (build arg) do frontend para os novos valores.

### Sem chave de IA

Sem `AI_API_KEY`, o backend usa o **`HeuristicProvider`**: um provider determinístico e offline que implementa o mesmo contrato `AIProvider`. A aplicação funciona de ponta a ponta — análise, matching, adaptação, validação e PDF — apenas sem a reclassificação semântica da vaga (o resto do sistema já é determinístico com ou sem IA). `GET /api/health` informa qual provider está ativo.

---

## API

| Método | Rota | Descrição |
| --- | --- | --- |
| `GET` | `/api/health` | Status e provider de IA ativo |
| `POST` | `/api/analyze` | Avalia o currículo **base** (+ confirmações de gap) contra a vaga. Não adapta nada. Retorna `pending_gap_questions` |
| `POST` | `/api/versions` | Cria as **3** variantes: `balanced`, `ats_focus`, `experience_focus` + `best_variant` (recomendação) |
| `POST` | `/api/revalidate` | Botão "Reanalisar": recalcula **match + validação + recomendação juntos** a partir de um currículo editado — nunca só a validação isolada |
| `POST` | `/api/pdf` | Gera o PDF (audita o currículo antes; não bloqueia mais a geração) |
| `GET` | `/api/versions` | Histórico de versões (apenas metadados, em memória) |
| `GET` | `/api/base-resume/skills` | Habilidades técnicas do currículo base (originais + adicionadas pela pessoa) |
| `POST` | `/api/base-resume/skills` | Adiciona uma habilidade ao currículo base |
| `POST` | `/api/base-resume/skills/remove` | Remove uma habilidade adicionada anteriormente |
| `POST` | `/api/gupy` | "Currículo versão Gupy": parágrafo de atividades + lista de palavras-chave, para ATS de campos separados (ver seção própria abaixo) |
| `GET` | `/api/jobs-feed/presets` | Buscas pré-definidas da aba Vagas |
| `GET` | `/api/jobs-feed?preset=...` | Vagas no Brasil da busca escolhida, com resumo (`include_unleveled=true` aceita título sem nível; `refresh=true` ignora o cache) |
| `GET` | `/api/jobs-feed/best` | Melhores matches: todas as vagas de tecnologia, ordenadas pelo score (`refresh=true` ignora o cache) |
| `GET` | `/api/jobs-feed/applied` | Vagas marcadas como candidatadas, mais recentes primeiro |
| `POST` | `/api/jobs-feed/{id}/action` | Marca uma vaga como salva, descartada ou candidatada (com ficha mínima da vaga, sem descrição) |

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"company":"Nubank","job_title":"Backend Python","description":"..."}'
```

---

## Camada de IA

`AIProvider` (`backend/app/ai/provider.py`) é uma interface abstrata com **uma única operação**, de análise, nunca de geração:

| Operação | Papel |
| --- | --- |
| `analyze_job_description` | Classifica requisitos como obrigatórios/desejáveis; reclassifica senioridade e cargo quando o parser determinístico não identifica |

A IA **não participa mais da validação do currículo adaptado nem da ordenação de ênfase** — essas duas etapas já eram, ou passaram a ser, 100% determinísticas (ver "Por que a geração automática nunca inventa experiência" e `app/validation/validate.py`). Isso não foi uma decisão por princípio: testamos as três operações que a IA fazia antes (análise da vaga, ênfase de adaptação, validação do adaptado) e só a primeira mostrou ganho real e repetível — a análise determinística por regex erra a classificação obrigatório/desejável em vagas escritas em texto corrido (sem cabeçalhos "Requisitos:"/"Diferenciais:"), e a IA corrige isso de forma consistente. A validação por IA, em contraste, se mostrou **instável**: o mesmo par currículo+vaga podia ser aprovado numa chamada e reprovado na seguinte sem nada ter mudado, inclusive sinalizando como "sem respaldo" uma frase do próprio currículo base — e o `FactualGuard` determinístico (compara cada palavra do adaptado com o vocabulário do base) já cobria a garantia central do sistema sozinho.

Implementações: `AnthropicProvider` (Claude, com structured outputs), `GeminiProvider` (Gemini, com `response_schema` a partir dos próprios modelos Pydantic) e `HeuristicProvider` (offline, usa a mesma análise determinística do resto do sistema). O provider ativo é resolvido em `backend/app/ai/factory.py` a partir de `AI_API_KEY` + `AI_PROVIDER` ("anthropic", padrão, ou "gemini"; "heuristic" força o modo offline mesmo com chave configurada).

Prompts centralizados em `backend/app/ai/prompts/` — nenhum prompt espalhado pelo código.

### Cache

`analyze_job_description` é chamada uma única vez por vaga (as 3 variantes da regra 9 reaproveitam a mesma análise, não reanalisam cada uma). Ainda assim, repetir a mesma vaga entre `/api/analyze` e `/api/versions`, ou uma nova tentativa após falha, dispara o mesmo pedido de novo — o **cache exato em processo** (`AsyncLRUCache`, `backend/app/ai/cache.py`) evita reprocessar: pedidos byte-a-byte idênticos reaproveitam a resposta anterior, e chamadas concorrentes com a mesma chave se juntam numa só.

`GET /api/health` expõe `ai_cache.job_analysis_entries`/`job_analysis_hit_rate` quando o provider ativo é remoto.

**Trade-off de privacidade:** o cache vive só em memória do processo, é limitado por tamanho (LRU, descarta o mais antigo) e é descartado ao reiniciar o servidor — nunca é gravado em disco. Ainda assim, é uma exceção deliberada à política geral do projeto de não persistir texto de vaga/currículo entre requisições (ver Segurança). Para desativar num deploy específico, instancie os providers com `AsyncLRUCache(maxsize=0)` (nunca retém nada de uma chamada para a outra) em vez do padrão `DEFAULT_MAXSIZE=128`.

---

## Versionamento

O currículo base é imutável (modelos Pydantic `frozen=True`). Cada vaga gera uma nova versão derivada:

```
Base Resume (BASE-v1)          (nunca modificado)
    ├─► Vaga Nubank ─► #001 balanced + #002 ats_focus + #003 experience_focus
    └─► Vaga Itaú   ─► #004 balanced + #005 ats_focus + #006 experience_focus
```

O pipeline compara um snapshot do base antes e depois e expõe `base_resume_untouched` em toda resposta.

---

## PDF

Gerado com **ReportLab**, nunca como screenshot:

- texto real e selecionável
- uma página, coluna única
- Helvetica (fonte padrão, sem `/FontFile` embutido)
- links clicáveis mantendo o rótulo textual
- sem tabelas, ícones ou imagens
- sem scores ou metadados internos da IA

Nome do arquivo (regra 15 — curto, sem cargo/score/versão/timestamp): `curriculo-caio-[empresa].pdf`, degradando para `curriculo-caio.pdf` quando não há empresa. Ex.: `curriculo-caio-microsoft.pdf`. Varia com o idioma do currículo (`resume-caio-...` em inglês, `curriculum-caio-...` em espanhol — ver "Currículo em outro idioma").

---

## Testes

```bash
cd backend && pytest        # ~189 testes
cd frontend && npx tsc --noEmit
```

Cobrem: análise da vaga, matching, aliases/taxonomia, proteção contra tecnologias inexistentes, confirmação de gaps (sim/não/não-tenho-certeza e seus efeitos no matching e na versão adaptada), geração das 3 estratégias e sua não-remoção/não-invenção de conteúdo, recomendação entre as 3 versões, validação factual, auto-correção, detecção de arquétipo, redações de resumo (todas passam pelo FactualGuard), imutabilidade do currículo base mesmo com confirmações, reanálise recalculando match+validação+recomendação juntos, geração e estrutura do PDF, nome de arquivo curto, vaga muito longa (>30k caracteres), vaga sem tecnologias, o currículo versão Gupy (parágrafo sem nenhuma palavra fora dos bullets do base, reordenação por relevância, keywords só com habilidades declaradas), a aba Vagas (adapters Greenhouse/InHire com respostas mockadas, filtro Brasil, presets, dedupe por URL, cache por empresa, falha isolada e ações persistidas), o currículo em outro idioma (consistência estrutural entre os 3 `base_resume*.py`, checagem factual determinística contra o vocabulário do próprio idioma, títulos de seção localizados no PDF, redações de arquétipo restritas a pt-br), e a camada HTTP.

> Duas suítes de `test_ai_factory.py` (`test_provider_padrao_com_chave_e_anthropic`, `test_provider_gemini`) podem falhar neste ambiente por incompatibilidade de versão entre os SDKs `anthropic`/`google-genai` instalados e `httpx` — é um problema de dependências pré-existente, não relacionado à lógica do CV Matcher.

---

## Segurança

- Chaves de IA vivem **apenas no backend**, lidas de `.env` via `pydantic-settings`. O frontend nunca as recebe.
- `.env` está no `.gitignore`; use `.env.example` como referência.
- CORS restrito às origens de `CORS_ORIGINS`.
- O histórico em memória guarda **apenas metadados** — descrições de vaga e textos de currículo não são persistidos.
