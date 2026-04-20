# VulnAutomate Enterprise Features

## Overview

VulnAutomate now includes enterprise-grade features for multi-LLM support, application registry, and comprehensive issue tracking.

---

## 1. Multi-LLM Provider Support

### Supported Providers

- **Claude** (Anthropic) - Default
- **OpenAI** (ChatGPT, GPT-4)
- **Google Gemini** (Google)
- **Extensible** - Add custom providers easily

### Configuration

```yaml
# config.yaml
llm:
  provider: claude        # claude, openai, google
  model: claude-opus-4-6  # or gpt-4, gemini-pro, etc.
  api_key: ${LLM_API_KEY}
  temperature: 0.7        # 0-1, lower = more deterministic
  max_tokens: 2000
```

### Supported Models

**Claude:**
- claude-opus-4-6 (top-tier reasoning)
- claude-sonnet-4-5 (fast & balanced)
- claude-haiku-3-5 (lightweight)

**OpenAI:**
- gpt-4 (most capable)
- gpt-4-turbo (faster)
- gpt-3.5-turbo (budget)

**Google Gemini:**
- gemini-pro (multi-modal)
- gemini-pro-vision

---

## 2. Application & Component Registry

Map your software architecture including applications, components, git repositories, app servers, and databases.

### Usage Example

```python
from VulnAutomate.app_registry import AppRegistry

registry = AppRegistry.load_from_file("app_registry.json")
repos = registry.get_git_repos("MyApp", "api-service")
servers = registry.get_app_servers("MyApp", environment="prod")
dbs = registry.get_databases("MyApp", "api-service")
```

---

## 3. Issue Tracking & Persistence

All vulnerability findings are tracked in SQLite (or PostgreSQL) with full audit history.

### Issue Status Lifecycle

- `open` - Newly discovered
- `in_progress` - Being remediated
- `resolved` - Fix applied
- `waived` - Accepted risk
- `duplicate` - Duplicate issue
- `closed` - Verification complete

### Supported Sources

- prisma (Prisma Cloud)
- qualys (Qualys scans)
- snyk (Snyk findings)
- checkmarx (Checkmarx scans)
- other (Additional sources)

### Usage Example

```python
from VulnAutomate.issue_tracker import SQLiteIssueStore, Issue

store = SQLiteIssueStore("./vuln_tracker.db")

issue = Issue(
    issue_id="VULN-2024-001",
    source="prisma",
    finding_id="PRISMA-123456",
    vulnerability_name="CVE-2024-1234",
    affected_component="requests",
    affected_version="2.25.0",
    severity="High"
)

store.add_issue(issue)
store.update_status("VULN-2024-001", "resolved", notes="Upgraded to 2.31.0")

# Query
open_issues = store.get_issues_by_status("open")
stats = store.get_statistics()
```

---

## 4. Configuration Formats

VulnAutomate supports YAML, JSON, and .properties files. Auto-detects format.

### YAML Example

```yaml
llm:
  provider: claude
  model: claude-opus-4-6
  api_key: ${LLM_API_KEY}

database:
  type: sqlite
  name: ./vuln_tracker.db

app_registry_file: ./app_registry.json
repo_path: ./target-repo
output_dir: ./vulnerability_logs
```

### Remote Database Configuration

```yaml
database:
  type: postgresql
  host: db.company.com
  port: 5432
  name: vuln_tracker
  username: ${DB_USER}
  password: ${DB_PASSWORD}
```

---

## 5. Loading Configuration

```python
from VulnAutomate.utils.config import ConfigLoader

# Auto-detect format
config = ConfigLoader.from_file("config.yaml")

# Explicit format
config = ConfigLoader.from_yaml("config.yaml")
config = ConfigLoader.from_json("config.json")
config = ConfigLoader.from_properties("config.properties")

# Environment variables (default)
config = ConfigLoader.from_env()

# Priority: file > env vars
config = ConfigLoader.from_env_or_file("config.yaml")
```

---

## 6. Full Integration Example

```python
from VulnAutomate.utils.config import ConfigLoader
from VulnAutomate.llm_providers import LLMProviderFactory
from VulnAutomate.app_registry import AppRegistry
from VulnAutomate.issue_tracker import SQLiteIssueStore
from VulnAutomate.pipeline import VulnAutomatePipeline

# Load configuration
config = ConfigLoader.from_file("config.yaml")

# Initialize LLM provider (supports any configured provider)
llm_provider = LLMProviderFactory.create(config.llm)

# Check provider health
if llm_provider.health_check():
    print(f"✓ {config.llm.provider} LLM ready")

# Load app registry
app_registry = AppRegistry.load_from_file(config.app_registry_file)

# Initialize issue tracking
issue_store = SQLiteIssueStore(config.database.name)
stats = issue_store.get_statistics()
print(f"Tracked issues: {stats['total_issues']}")

# Run pipeline
pipeline = VulnAutomatePipeline(config)
results = pipeline.process_prisma_report("prisma_report.xlsx")
```

---

## 7. LLM Provider Selection Guide

| Provider | Speed | Cost | Accuracy | Use Case |
|----------|-------|------|----------|----------|
| Claude Haiku | ⚡⚡⚡ | $ | ⭐⭐⭐⭐ | High-volume |
| Claude Sonnet | ⚡⚡ | $$ | ⭐⭐⭐⭐⭐ | Default choice |
| Claude Opus | ⚡ | $$$ | ⭐⭐⭐⭐⭐ | Complex cases |
| GPT-3.5-turbo | ⚡⚡⚡ | $ | ⭐⭐⭐⭐ | Budget |
| GPT-4 | ⚡⚡ | $$$$ | ⭐⭐⭐⭐⭐ | High accuracy |
| Gemini | ⚡⚡ | $$ | ⭐⭐⭐⭐ | Multi-modal |

---

## 8. Database Schema

**Issues table:**
- issue_id (PRIMARY KEY)
- source (prisma, qualys, etc.)
- finding_id (from tool)
- vulnerability_name
- affected_component
- affected_version
- severity
- cve (optional)
- status (open, resolved, etc.)
- created_at, last_updated, resolved_at
- assigned_to
- jira_ticket, pr_url (optional)

**Issue_history table:**
- issue_id (FOREIGN KEY)
- timestamp
- status (at this point)
- notes
- actor (who made change)

---

## 9. Database Queries

```sql
-- Count by severity
SELECT severity, COUNT(*) FROM issues GROUP BY severity;

-- Unresolved issues for component
SELECT * FROM issues 
WHERE affected_component = 'api-service' AND status != 'resolved';

-- Issue audit trail
SELECT * FROM issue_history 
WHERE issue_id = 'VULN-001' ORDER BY timestamp DESC;

-- Issues resolved in last 7 days
SELECT * FROM issues
WHERE resolved_at >= datetime('now', '-7 days');
```

---

## 10. Production Deployment

### Docker Example

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV LLM_PROVIDER=claude
ENV LLM_MODEL=claude-opus-4-6

CMD ["python", "main.py", "prisma_report.xlsx", \
     "--config", "config.yaml", "--log-level", "INFO"]
```

### Kubernetes ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: vulnautomate-config
data:
  config.yaml: |
    llm:
      provider: claude
      model: claude-opus-4-6
    database:
      type: postgresql
      host: postgres
      port: 5432
---
apiVersion: v1
kind: Secret
metadata:
  name: vulnautomate-secrets
type: Opaque
stringData:
  LLM_API_KEY: "sk-..."
  DB_PASSWORD: "..."
```

---

## 11. Troubleshooting

### LLM Provider Errors

```
Error: Failed to parse LLM response as JSON
→ Verify API key is set
→ Check model name is valid
→ Verify rate limits not exceeded
→ Try re-running with DEBUG logging
```

### Database Issues

```
Error: Failed to connect to PostgreSQL
→ Verify host and port
→ Check credentials
→ Ensure database exists
→ Check network access
```

### App Registry Loading

```
Warning: Failed to load app registry
→ Verify file path is correct
→ Validate JSON structure
→ Check file read permissions
```

---

## 12. Files Added

- `VulnAutomate/llm_providers.py` - Multi-provider LLM abstraction
- `VulnAutomate/app_registry.py` - Application component registry
- `VulnAutomate/issue_tracker.py` - Issue persistence layer
- `config.example.yaml` - YAML configuration example
- `config.example.properties` - Properties file example
- `app_registry.example.json` - Example application registry
- `tests/test_llm_providers.py` - LLM provider tests
- `tests/test_app_registry.py` - Registry tests
- `tests/test_issue_tracker.py` - Tracker tests

---

## 13. All Tests Passing

✅ 26/26 tests passing
- 5 app registry tests
- 3 issue tracker tests  
- 3 LLM provider tests
- Updated classifier and config tests
- Documentation and parser tests

Run: `pytest tests/ -v`
