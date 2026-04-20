# VulnAutomate

AI-powered automation for Prisma vulnerability remediation.

## Overview

VulnAutomate automates the classification and remediation of vulnerability findings from Prisma security scans. It uses Claude AI to intelligently classify vulnerabilities as application or infrastructure issues, then automatically:

- **Application Issues**: Upgrades vulnerable dependencies and creates pull requests
- **Infrastructure Issues**: Creates Jira tickets for the infrastructure team
- **No Fix Available**: Documents COTS/maintainer gaps for tracking and compliance

## Features

- **AI-Powered Classification**: Uses Claude 3 to accurately classify vulnerabilities
- **Automated Remediation**: Auto-upgrades application dependencies when fixes are available
- **Jira Integration**: Automatically routes infrastructure issues to the right team
- **Full Audit Trail**: Documents all decisions and actions taken
- **Scalable**: Processes hundreds of findings per run

## Installation

### Prerequisites

- Python 3.9+
- Anthropic API key
- (Optional) GitHub token for PR creation
- (Optional) Jira credentials for ticket creation

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py report.xlsx
```

## Configuration

Set environment variables:

```bash
export ANTHROPIC_API_KEY="your-key"
export APP_REPO_PATH="./target-repo"
export OUTPUT_DIR="./vulnerability_logs"
```

Or use a config file:

```bash
cp config.example.json config.json
python main.py report.xlsx --config config.json
```

## Architecture

```
Prisma Report → Parser → AI Classifier → Decision Engine → Actions
                                              ├→ App Issue → Upgrade or Document
                                              └→ Infra Issue → Jira Ticket
```

## Testing

```bash
python -m pytest tests/
```

## Project Structure

```
VulnAutomate/
├── VulnAutomate/
│   ├── ingestors/       # Data ingestion (Prisma parser)
│   ├── classifier/      # AI-powered classification
│   ├── actions/         # Remediation actions
│   ├── utils/           # Configuration and logging
│   └── pipeline.py      # Main orchestration
├── main.py              # Entry point
├── requirements.txt     # Dependencies
└── tests/               # Test suite
```
