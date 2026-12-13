cat > README.md <<'EOF'
# NETRUNNER

<p align="center">
  <strong>TACTICAL INTELLIGENCE & RECONNAISSANCE PLATFORM</strong>
  <br>
  Network Reconnaissance · System Intelligence · OSINT · Local AI
</p>

---

NETRUNNER is a modular reconnaissance and intelligence platform built for Termux and Linux environments.

Designed as a portable cyberdeck, it combines network discovery, wireless security assessment, DNS intelligence, news monitoring, system diagnostics and a modular local AI engine.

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

NETRUNNER includes a modular AI architecture designed to support local intelligence and contextual analysis.

### AI Engine

Central interface responsible for AI mode selection and context management.

Available modes:
- `AUTO`
- `LOCAL`
- `CLOUD`

### Local AI

Local AI engine capable of processing supported queries and reconnaissance context.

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

The interactive terminal interface provides three operational commands:

| Command | Function |
|---|---|
| WORLD INTEL | News intelligence collection |
| DOMAIN INTEL | DNS reconnaissance |
| SYSTEM DIAGNOSTICS | Inspect AI engine status |
| DISCONNECT | Exit NETRUNNER |

The Command Deck focuses on reconnaissance operations and system diagnostics.

The Neural Link interactive interface is no longer part of the main menu.

Additional reconnaissance modules remain independently accessible.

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
