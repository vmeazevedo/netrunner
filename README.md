# NETRUNNER

<p align="center">
  <strong>TACTICAL INTELLIGENCE & RECONNAISSANCE PLATFORM</strong>
  <br>
  Network Reconnaissance · System Intelligence · OSINT · Neural Core
</p>

---

NETRUNNER is a modular reconnaissance and intelligence platform built for Termux and Linux environments.

Designed as a portable cyberdeck, it combines network discovery, wireless security assessment, DNS intelligence, news monitoring, system diagnostics and a contextual local AI assistant.

## Core Modules

### 1. WiFi Recon

Wireless network discovery and security assessment using Termux:API.

- SSID identification
- Security protocol detection
- Signal strength inspection
- Open network detection
- WEP and TKIP identification
- WPA2 and WPA3 classification
- WPS detection

### 2. Net Recon

Local network discovery and service reconnaissance powered by Nmap.

- Automatic network detection
- Gateway identification
- Live host discovery
- IP and MAC inventory
- Vendor and hostname identification
- Open port discovery
- Service and version detection
- SSH fingerprint collection

### 3. DNS Recon

Domain intelligence and DNS record inspection.

Supported records:
- A
- AAAA
- MX
- NS
- CNAME
- TXT

Security checks:
- SPF detection
- DMARC detection
- DNS query error tracking
- Record inventory and summary

### 4. News Recon

RSS-based intelligence monitoring using Google News RSS.

Monitoring categories:
- Artificial Intelligence
- Technology
- Economy
- World
- Cybersecurity

Features:
- Multiple search queries per category
- News deduplication
- Source and publication date extraction
- Article links
- SQLite historical database
- New article identification

### 5. System Recon

Android and Linux system diagnostics.

- CPU architecture and utilization
- CPU core count
- Memory usage
- Storage capacity
- Battery status and health
- Android version and SDK
- Device manufacturer and model
- Kernel information
- System uptime
- Network interfaces
- Running processes

## Neural Core

NETRUNNER includes a modular AI architecture.

### AI Engine

Central interface responsible for AI mode selection and context management.

Available modes:
- `AUTO`
- `LOCAL`
- `CLOUD`

### Local AI

Offline rule-based assistant capable of responding to supported commands and analyzing reconnaissance results.

### AI Context

Persistent context storage using JSON.

Location:

`data/ai/context.json`

The context engine supports:
- Loading reconnaissance data
- Saving collected information
- Retrieving module context
- Clearing stored context
- Persistent data across sessions

### Cloud AI

Cloud integration is currently not configured.

## Command Deck

The interactive terminal interface currently provides:

| Command | Function |
|---|---|
| WORLD INTEL | News intelligence collection |
| DOMAIN INTEL | DNS reconnaissance |
| NEURAL LINK | Interact with the local AI |
| SYSTEM DIAGNOSTICS | Inspect AI engine status |

Additional reconnaissance modules are available independently.

## Project Structure

```text
NETRUNNER/
├── core/
│   ├── __init__.py
│   ├── ai_engine.py
│   ├── ai_local.py
│   ├── ai_cloud.py
│   ├── ai_context.py
│   └── ui.py
├── data/
│   ├── ai/
│   │   └── context.json
│   └── news_recon/
│       └── news_recon.db
├── tools/
│   ├── dns_recon/
│   │   └── dns_recon.py
│   ├── net_recon/
│   │   └── net_recon.py
│   ├── news_recon/
│   │   └── news_recon.py
│   ├── system_recon/
│   │   └── system_recon.py
│   └── wifi_recon/
│       └── wifi_recon.py
├── main.py
└── requirements.txt
```

## Requirements

- Python 3
- Git
- Nmap
- Termux
- Termux:API

Python dependencies:

- Rich
- Textual
- Feedparser
- dnspython

## Installation

### Termux

Install system packages:

```bash
pkg update && pkg upgrade
pkg install python git nmap termux-api
```

Clone the repository:

```bash
git clone https://github.com/vmeazevedo/netrunner.git
cd netrunner
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Install and configure the Termux:API Android application for wireless and battery inspection features.

## Execution

Start the main interface:

```bash
python main.py
```

Individual reconnaissance modules can also be executed directly:

```bash
python tools/wifi_recon/wifi_recon.py
python tools/net_recon/net_recon.py
python tools/dns_recon/dns_recon.py
python tools/news_recon/news_recon.py
python tools/system_recon/system_recon.py
```

## Development Status

NETRUNNER is under active development.

| Component | Status |
|---|---|
| WiFi Recon | Implemented |
| Net Recon | Implemented |
| DNS Recon | Implemented |
| News Recon | Implemented |
| System Recon | Implemented |
| AI Engine | Implemented |
| Local AI | Implemented |
| Persistent AI Context | Implemented |
| Cloud AI | Not configured |
| Full Command Deck Integration | In progress |

## Security Notice

NETRUNNER is intended for authorized security assessments, personal infrastructure monitoring and intelligence gathering.

Only scan networks, devices and domains that you own or have explicit permission to assess.

---

<p align="center">
  <strong>NETRUNNER // NEURAL SYSTEM</strong>
  <br>
  <em>Observe. Analyze. Adapt.</em>
</p>
