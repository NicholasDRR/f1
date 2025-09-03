# Proposta: Assistente IA Corporativo com RAG
**Por: Nicholas dos Reis Ribeiro - Desenvolvedor Pleno IA**

## 1. Estratégia de Captura e Indexação

### Pipeline de Ingestão (Python + FastAPI)

**Extração de Dados:**
```python
- PDFs: PyMuPDF + OCR quando necessário
- Wikis: BeautifulSoup4 + Selenium para scraping controlado  
- Tickets: APIs REST (experiência com integrações)
- SharePoint: Integração via APIs (experiência comprovada)
```

**Processamento e Chunking:**
- **Pandas** para manipulação e limpeza de dados estruturados
- Chunking de 512-1024 tokens com overlap de 15%
- Preservação de metadados (autor, data, departamento, projeto)
- **MongoDB** para armazenar documentos originais + metadados estruturados

**Indexação Vetorial:**
- **PostgreSQL + pgvector** (aproveitando expertise em PostgreSQL)
- Embeddings com **sentence-transformers** (open-source, hospedável)
- Índices híbridos: vetorial + full-text search
- **Redis** para cache de embeddings frequentes

## 2. Stack Tecnológica Baseada em Experiência

### Embeddings
**Sentence-BERT multilíngue (padrão-br)**
- Modelo open-source hospedável internamente
- Fine-tuning possível com dados corporativos
- Custo zero de API calls
- Performance adequada para português técnico

### LLM Principal
**Estratégia Híbrida:**
- **Ollama** (Llama 3.1 70B) para queries internas sensíveis
- **OpenAI GPT-4o** para casos complexos via API
- **Anthropic Claude** como fallback (experiência com ambas APIs)

**Justificativa:** Balancear custo, segurança e performance baseado no tipo de query.

## 3. Arquitetura Técnica Detalhada

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Data Sources  │    │   Ingest API     │    │   PostgreSQL    │
│                 │    │  (FastAPI)       │    │   + pgvector    │
├─────────────────┤    ├──────────────────┤    ├─────────────────┤
│ • SharePoint    │───▶│ • PDF Parser     │───▶│ • Embeddings    │
│ • Confluence    │    │ • Web Scraper    │    │ • Documents     │
│ • Jira Tickets  │    │ • Chunk Creator  │    │ • Metadata      │
│ • Local PDFs    │    │ • Embedder       │    │ • Audit Logs    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                           ┌────▼────┐              ┌────▼────┐
                           │  Redis  │              │ MongoDB │
                           │ (Cache) │              │(Raw Docs)│
                           └─────────┘              └─────────┘
                                │                        │
┌─────────────────┐    ┌──────────▼──────┐    ┌─────────▼───────┐
│   Frontend      │    │   RAG API       │    │   Retrieval     │
│                 │    │  (FastAPI)      │    │    Service      │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • React Web     │◄───│ • Query Router  │◄───│ • Vector Search │
│ • WhatsApp Bot  │    │ • Context Build │    │ • Reranking     │
│ • Slack Bot     │    │ • LLM Caller    │    │ • Access Filter │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Implementação com Stack Familiar

**Backend Core (FastAPI + Python):**
```python
/app
  /api
    /routes          # Endpoints REST
    /services        # Lógica de negócio  
    /models          # SQLAlchemy models
    /utils           # Helpers (Pandas, embeddings)
  /core
    /config          # Settings
    /security        # JWT, OAuth2
    /database        # PostgreSQL + MongoDB
```

**Serviços de Automação (N8N + Custom):**
- **N8N workflows** para ingestão automatizada
- **Docker containers** para isolar processamento
- **Cron jobs** para sync incremental
- **Power Automate** para integração Office 365

## 4. Monitoramento e Operação

### Métricas de Performance

**Custo (Otimizado):**
- Embeddings locais: $0 por documento processado
- LLM híbrido: ~$0.10-0.30 per query (avg)
- Infraestrutura: AWS EC2 + RDS (~$500/mês inicial)
- **ROI Target**: Economia de 2+ FTEs em 6 meses

**Latência (SLA Realista):**
- Retrieval: <800ms (PostgreSQL otimizado)
- Generation: <4s (modelo local) / <2s (API)
- Cache hit: <200ms para queries frequentes
- **Target geral**: <5s para 90% das queries

**Qualidade (Métricas Acionáveis):**
- **User feedback**: Sistema de rating integrado no chat
- **Citation accuracy**: >85% das respostas com fontes válidas
- **Query success rate**: <10% de "não sei" em conhecimento existente
- **A/B testing**: Prompts, retrieval strategies, chunking methods

### Segurança Pragmática

**Autenticação (OAuth2 + JWT):**
```python
- SSO corporativo via Azure AD/Google Workspace
- Tokens com scopes granulares por departamento
- Rate limiting por usuário/departamento
- Audit logs estruturados (JSON no PostgreSQL)
```

**Proteção de Dados:**
- **Encryption at rest**: PostgreSQL + MongoDB com TDE
- **Access control**: RBAC baseado em metadados de documento
- **Data retention**: Auto-delete via scheduled jobs
- **Sanitização**: Regex patterns para remover PII durante ingest

### Implementação Faseada

**MVP (30 dias):**
- Ingestão de PDFs técnicos críticos
- Chat web básico (React + FastAPI)
- PostgreSQL + embeddings locais
- Métricas básicas (latência, uso)

**V1 (60 dias):**
- Integração SharePoint + Confluence
- WhatsApp/Slack bots (experiência com chatbots)
- Sistema de feedback e métricas
- Deployment containerizado (Docker)

**V2 (90 dias):**
- Fine-tuning de embeddings no domínio
- Dashboard analytics completo
- Otimizações de performance
- Compliance audit ready

### Vantagens da Abordagem

**Técnicas:**
- Stack familiar = desenvolvimento mais rápido
- Open-source core = controle total + baixo custo
- Arquitetura modular = iteração ágil
- Híbrido local/cloud = flexibilidade operacional

**Operacionais:**
- Aproveitamento de automações existentes (N8N, Make)
- Integração natural com ferramentas já usadas na empresa
- ROI mensurável desde MVP
- Path claro para escalar conforme sucesso

**Próximos Passos Sugeridos:**
1. Validar stack tecnológica com TI corporativo
2. Definir conjunto inicial de documentos críticos  
3. Estabelecer métricas de sucesso específicas do negócio
4. Criar cronograma detalhado de implementação
