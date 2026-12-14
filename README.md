# NETRUNNER

Portable Reconnaissance & Intelligence Platform.

O NETRUNNER é um ambiente modular de reconhecimento e análise de informações, desenvolvido inicialmente para Android com Termux, mas preparado para execução em distribuições Linux.

O objetivo é transformar um celular ou computador Linux em um cyberdeck portátil, com ferramentas de rede, DNS, Wi-Fi, notícias, diagnóstico de sistema e um Neural Core para análise dos dados coletados.

---

## 1. MODULES

| Module | Function |
|---|---|
| WiFi Recon | Reconhecimento de redes Wi-Fi |
| Net Recon | Descoberta de dispositivos, portas e serviços |
| DNS Recon | Consulta e análise de registros DNS |
| News Recon | Coleta e organização de notícias |
| System Recon | Diagnóstico do sistema |
| Neural Core | Interpretação dos dados coletados |
| Command Deck | Interface principal de operação |

---

## 2. REQUIREMENTS

### Python

Python 3.10 ou superior.

Dependências Python:

- rich
- textual
- feedparser
- dnspython

Ferramentas externas:

- Nmap
- Dig
- OpenSSH
- Git
- cURL

---

# 3. INSTALLATION — TERMUX

## Step 1 — Install Termux

Instale o Termux pela F-Droid:

https://f-droid.org/packages/com.termux/

Instale também o Termux:API:

https://f-droid.org/packages/com.termux.api/

As duas aplicações devem ter a mesma origem de instalação.

## Step 2 — Update system

```bash
pkg update && pkg upgrade -y
```

## Step 3 — Install dependencies

```bash
pkg install -y python git curl nmap dnsutils openssh termux-api
```

## Step 4 — Clone repository

```bash
git clone https://github.com/SEU-USUARIO/netrunner.git
cd netrunner
```

Substitua a URL acima pelo endereço real do repositório.

## Step 5 — Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Step 6 — Initialize

```bash
python main.py
```

---

# 4. INSTALLATION — DEBIAN / UBUNTU / KALI

## Step 1 — Update system

```bash
sudo apt update && sudo apt upgrade -y
```

## Step 2 — Install dependencies

```bash
sudo apt install -y python3 python3-pip python3-venv git curl nmap dnsutils openssh-server
```

## Step 3 — Clone repository

```bash
git clone https://github.com/SEU-USUARIO/netrunner.git
cd netrunner
```

Substitua a URL pelo endereço real do repositório.

## Step 4 — Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Step 5 — Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Step 6 — Initialize

```bash
python main.py
```

---

# 5. INSTALLATION — ARCH LINUX

## Step 1 — Update system

```bash
sudo pacman -Syu
```

## Step 2 — Install dependencies

```bash
sudo pacman -S --needed python python-pip python-virtualenv git curl nmap bind openssh
```

## Step 3 — Clone repository

```bash
git clone https://github.com/SEU-USUARIO/netrunner.git
cd netrunner
```

## Step 4 — Create virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

## Step 5 — Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Step 6 — Initialize

```bash
python main.py
```

---

# 6. SSH ACCESS

O NETRUNNER pode ser administrado remotamente por SSH utilizando aplicações como Termius.

### Termux

Instale o OpenSSH:

```bash
pkg install openssh
```

Defina a senha do usuário:

```bash
passwd
```

Inicie o servidor:

```bash
sshd
```

O Termux utiliza a porta 8022 por padrão.

Descubra o usuário:

```bash
whoami
```

Descubra o IP:

```bash
ip -br addr
```

### Termius

Crie um novo Host com:

- Address: IP do dispositivo
- Port: 8022
- Username: resultado de `whoami`
- Password: senha configurada anteriormente

### Linux

Instale e inicie o serviço SSH:

Debian / Ubuntu / Kali:

```bash
sudo systemctl enable --now ssh
```

Arch Linux:

```bash
sudo systemctl enable --now sshd
```

Consulte o endereço IP:

```bash
hostname -I
```

A porta padrão é 22.

---

# 7. ANDROID CONFIGURATION

No Android, permita o acesso do Termux à localização e aos dispositivos próximos quando solicitado pelo sistema.

O módulo WiFi Recon utiliza o Termux:API para obter informações da conexão e das redes disponíveis.

Algumas funções dependem das permissões e das limitações impostas pela versão do Android.

Os módulos de bateria, armazenamento e informações específicas do Android não possuem equivalência direta em distribuições Linux convencionais.

---

# 8. PROJECT STRUCTURE

```text
netrunner/
│
├── core/
│   ├── ai_cloud.py
│   ├── ai_context.py
│   ├── ai_engine.py
│   ├── ai_local.py
│   └── ui.py
│
├── data/
│   ├── ai/
│   │   └── context.json
│   └── news_recon/
│       └── news_recon.db
│
├── logs/
│
├── tools/
│   ├── dns_recon/
│   ├── net_recon/
│   ├── news_recon/
│   ├── system_recon/
│   └── wifi_recon/
│
├── main.py
├── requirements.txt
└── README.md
```

---

# 9. NEURAL CORE

O Neural Core é responsável por centralizar o contexto das operações e permitir consultas sobre os dados coletados.

O sistema possui:

- AI Engine
- Local AI
- Context Manager
- Cloud AI interface

O contexto é armazenado em:

```text
data/ai/context.json
```

O mecanismo Local AI atual utiliza Python para interpretar os dados de reconhecimento e responder a consultas.

A interface Cloud AI está preparada, mas depende de configuração externa.

---

# 10. OPERATION

Inicie o ambiente:

```bash
cd ~/netrunner
python main.py
```

O Command Deck disponibiliza:

- WORLD INTEL
- DOMAIN INTEL
- SYSTEM DIAGNOSTICS
- DISCONNECT

---

# 11. UPDATE

Para atualizar o repositório:

```bash
cd ~/netrunner
git pull
```

Para atualizar as dependências:

```bash
pip install -r requirements.txt --upgrade
```

---

# 12. NOTES

- O projeto foi desenvolvido inicialmente no Termux.
- Algumas funcionalidades são específicas do Android.
- A execução em Linux convencional depende das ferramentas disponíveis no sistema.
- O Nmap deve ser utilizado somente em redes e dispositivos nos quais você possui autorização para realizar testes.
- Os arquivos de contexto e bancos SQLite podem conter dados coletados durante as operações. Preserve-os ao migrar uma instalação, caso queira manter o histórico.
- Não compartilhe senhas, chaves SSH ou informações privadas no repositório.

---

**NETRUNNER — Portable Intelligence Environment**


---

# 13. NEURAL LINK — LOCAL LLM

The NETRUNNER Neural Link integrates llama.cpp through the `llama-server` executable.

The AIEngine automatically starts the local inference server when a model response is requested.

## Termux installation

```bash
pkg install llama-cpp
```

Verify installation:

```bash
llama-server --version
```

Test executable location:

```bash
command -v llama-server
```

## Model configuration

The model is downloaded automatically from Hugging Face by llama.cpp when the server starts for the first time.

| Parameter | Configuration |
|---|---|
| Model | HauhauCS/Qwen3.5-2B-Uncensored-HauhauCS-Aggressive:Q4_K_M |
| Runtime | llama.cpp |
| Server | llama-server |
| Context size | 4096 tokens |
| Maximum context data | 2000 characters |
| Host | 127.0.0.1 |
| Port | 8080 |
| Health endpoint | /health |
| Generation endpoint | /completion |
| Reasoning format | none |
| Multimodal projector | disabled |

## Automatic initialization

No manual server startup is required.

The AIEngine:

1. Checks whether the local server is online.
2. Locates the `llama-server` executable.
3. Starts the server when necessary.
4. Downloads the Hugging Face model on first use.
5. Waits up to 300 seconds for initialization.
6. Sends inference requests to the local API.
7. Terminates its managed server during application shutdown.

## Server logs

```text
logs/netrunner-llama-server.log
```

Monitor logs:

```bash
tail -f logs/netrunner-llama-server.log
```

## Manual server test

```bash
llama-server \
  -hf "HauhauCS/Qwen3.5-2B-Uncensored-HauhauCS-Aggressive:Q4_K_M" \
  -c 4096 \
  --host 127.0.0.1 \
  --port 8080 \
  --no-mmproj \
  --reasoning-format none
```

Check server health:

```bash
curl http://127.0.0.1:8080/health
```

Stop the manually started server with `CTRL+C`.

## Important

- The first model initialization requires internet access.
- Subsequent use may rely on the locally cached model files.
- Model download and inference require additional storage and RAM.
- The server listens only on localhost and is not exposed to the local network.
- The `llama-cpp` package is a Termux installation requirement.
- Other Linux distributions must install a compatible llama.cpp build and make `llama-server` available in PATH.
- Cloud AI is not configured by default.

---
