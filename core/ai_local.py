import platform
import os
from datetime import datetime


class LocalAI:

    def __init__(self):
        self.name = "NETRUNNER LOCAL AI"
        self.version = "0.5"

    def get_status(self):
        return {
            "name": self.name,
            "version": self.version,
            "mode": "OFFLINE",
            "status": "READY"
        }

    def ask(self, prompt, context=None):

        original_prompt = prompt.strip()
        prompt = original_prompt.lower()

        if not prompt:
            return "Empty prompt."

        if any(word in prompt for word in ["hello", "oi", "ola", "olá"]):
            return "NEURAL CORE ONLINE. Como posso ajudar?"

        if "system" in prompt or "sistema" in prompt:
            return self.system_info()

        if "time" in prompt or "hora" in prompt:
            return self.current_time()

        if "help" in prompt or "ajuda" in prompt:
            return self.help()

        if context:
            response = self.analyze_context(prompt, context)

            if response:
                return response

        return (
            "Não encontrei informações suficientes para responder. "
            "Carregue dados de reconhecimento ou tente outro comando."
        )

    def analyze_context(self, prompt, context):

        dns = context.get("dns_recon", {})
        wifi = context.get("wifi_recon", {})
        network = context.get("network_recon", {})

        dns_keywords = [
            "dns", "dominio", "domínio", "registro",
            "registros", "spf", "dmarc", "mx",
            "aaaa", "cname", "nameserver",
            "email", "e-mail", "txt record",
            "consulta dns", "servidor de email"
        ]

        if dns and any(word in prompt for word in dns_keywords):
            response = self.analyze_dns(prompt, dns)

            if response:
                return response

        wifi_keywords = [
            "wifi", "wi-fi", "wireless", "sem fio",
            "ssid", "wpa", "wps", "sinal",
            "redes", "rede aberta", "rede fraca",
            "seguranca", "segurança"
        ]

        if wifi and any(word in prompt for word in wifi_keywords):
            response = self.analyze_wifi(prompt, wifi)

            if response:
                return response

        if wifi and any(word in prompt for word in [
            "quantas redes", "total de redes",
            "redes encontradas", "analise do wifi",
            "análise do wifi", "analise das redes",
            "análise das redes"
        ]):
            return self.analyze_wifi(prompt, wifi)

        if network:
            response = self.analyze_network(prompt, network)

            if response:
                return response

        return None

    def analyze_dns(self, prompt, dns):

        records = dns.get("records", {})
        domain = dns.get("domain", "N/A")

        if dns.get("status") == "not_found":
            return f"O domínio {domain} não foi encontrado."

        if any(word in prompt for word in [
            "spf", "dmarc", "email", "e-mail",
            "servidor de email", "servidor de e-mail"
        ]):
            if "spf" in prompt and "dmarc" not in prompt:
                return (
                    f"Análise SPF de {domain}:\n"
                    f"SPF: {'ENCONTRADO' if dns.get('spf') else 'NÃO ENCONTRADO'}"
                )

            if "dmarc" in prompt and "spf" not in prompt:
                return (
                    f"Análise DMARC de {domain}:\n"
                    f"DMARC: {'ENCONTRADO' if dns.get('dmarc') else 'NÃO ENCONTRADO'}"
                )

            return (
                f"SEGURANÇA DE EMAIL - {domain}\n"
                f"SPF: {'ENCONTRADO' if dns.get('spf') else 'NÃO ENCONTRADO'}\n"
                f"DMARC: {'ENCONTRADO' if dns.get('dmarc') else 'NÃO ENCONTRADO'}"
            )

        record_types = {
            "a": "A",
            "aaaa": "AAAA",
            "mx": "MX",
            "ns": "NS",
            "cname": "CNAME",
            "txt": "TXT"
        }

        requested_record = next(
            (
                record_types[word]
                for word in record_types
                if word in prompt.split()
            ),
            None
        )

        if requested_record:
            values = records.get(requested_record, [])

            if not isinstance(values, list) or not values:
                return (
                    f"Nenhum registro {requested_record} "
                    f"encontrado para {domain}."
                )

            details = "\n".join(
                f"- {value}" for value in values
            )

            return (
                f"REGISTROS {requested_record} - {domain}\n"
                f"Quantidade: {len(values)}\n"
                f"{details}"
            )

        if any(word in prompt for word in [
            "erro", "erros", "timeout", "falha"
        ]):
            errors = dns.get("errors", [])

            if not errors:
                return "Nenhum erro de consulta DNS foi registrado."

            return (
                f"Foram identificados {len(errors)} tipos de consulta "
                f"com erro:\n"
                + "\n".join(f"- {item}" for item in errors)
            )

        if any(word in prompt for word in [
            "quantos", "quantas", "quantidade",
            "total", "numero", "número"
        ]):
            return (
                f"Foram encontrados {dns.get('total_records', 0)} "
                f"registros DNS para {domain}."
            )

        if any(word in prompt for word in [
            "analise", "análise", "resumo",
            "relatorio", "relatório", "dns",
            "dominio", "domínio"
        ]):
            details = []

            for record_type, values in records.items():
                if isinstance(values, list):
                    count = len(values)
                else:
                    count = 0

                details.append(f"{record_type}: {count}")

            return (
                f"DNS RECON SUMMARY\n"
                f"Domínio: {domain}\n"
                f"Total de registros: {dns.get('total_records', 0)}\n"
                + "\n".join(details)
                + f"\nSPF: {'FOUND' if dns.get('spf') else 'NOT FOUND'}"
                + f"\nDMARC: {'FOUND' if dns.get('dmarc') else 'NOT FOUND'}"
                + f"\nErros: {len(dns.get('errors', []))}"
                + f"\nStatus: {dns.get('status', 'N/A')}"
            )

        return None

    def analyze_wifi(self, prompt, wifi):

        networks = wifi.get("networks", [])
        total = wifi.get("total_networks", len(networks))

        if any(word in prompt for word in [
            "quantas", "quantidade", "total",
            "encontradas", "encontrados"
        ]):
            return f"Foram encontradas {total} redes Wi-Fi."

        if any(word in prompt for word in [
            "aberta", "abertas", "open"
        ]):
            opened = [
                net for net in networks
                if net.get("assessment") == "OPEN - RISK"
            ]

            if not opened:
                return "Nenhuma rede aberta foi identificada."

            names = "\n".join(
                f"- {net['ssid']}"
                for net in opened
            )

            return (
                f"Foram identificadas {len(opened)} redes abertas:\n"
                f"{names}"
            )

        if any(word in prompt for word in [
            "fraca", "fracas", "vulneravel", "vulneráveis",
            "vulnerabilidade", "risco", "riscos"
        ]):
            risky = [
                net for net in networks
                if net.get("risk") == "high"
            ]

            if not risky:
                return "Nenhuma rede com risco alto foi identificada."

            details = "\n".join(
                f"- {net['ssid']}: {net['assessment']}"
                for net in risky
            )

            return (
                f"Foram identificadas {len(risky)} redes com risco alto:\n"
                f"{details}"
            )

        if "wps" in prompt:
            wps_networks = [
                net for net in networks
                if net.get("wps")
            ]

            if not wps_networks:
                return "Nenhuma rede com WPS identificado."

            names = "\n".join(
                f"- {net['ssid']}"
                for net in wps_networks
            )

            return (
                f"WPS identificado em {len(wps_networks)} redes:\n"
                f"{names}"
            )

        if any(word in prompt for word in [
            "wpa3", "wpa2", "wep", "tkip"
        ]):
            protocol = next(
                (word.upper() for word in ["wpa3", "wpa2", "wep", "tkip"]
                 if word in prompt),
                None
            )

            matches = [
                net for net in networks
                if protocol in net.get("security", "").upper()
            ]

            if not matches:
                return f"Nenhuma rede com {protocol} foi identificada."

            names = "\n".join(
                f"- {net['ssid']}: {net['security']}"
                for net in matches
            )

            return f"Redes com {protocol}:\n{names}"

        if any(word in prompt for word in [
            "sinal", "forte", "fortes", "intensidade",
            "mais perto", "proxima", "próxima"
        ]):
            valid = []

            for net in networks:
                try:
                    signal = int(net.get("signal_dbm"))
                    valid.append((signal, net))
                except (ValueError, TypeError):
                    continue

            if not valid:
                return "Não há informações suficientes sobre a intensidade do sinal."

            strongest = max(valid, key=lambda item: item[0])
            weakest = min(valid, key=lambda item: item[0])

            if "fraco" in prompt or "fracas" in prompt:
                signal, net = weakest
                return (
                    f"Sinal mais fraco identificado:\n"
                    f"SSID: {net['ssid']}\n"
                    f"Intensidade: {signal} dBm"
                )

            signal, net = strongest

            return (
                f"Rede com sinal mais forte:\n"
                f"SSID: {net['ssid']}\n"
                f"Intensidade: {signal} dBm"
            )

        if any(word in prompt for word in [
            "analise", "análise", "resumo",
            "relatorio", "relatório", "wifi"
        ]):
            high = sum(
                1 for net in networks
                if net.get("risk") == "high"
            )

            medium = sum(
                1 for net in networks
                if net.get("risk") == "medium"
            )

            low = sum(
                1 for net in networks
                if net.get("risk") == "low"
            )

            return (
                "WIFI RECON SUMMARY\n"
                f"Redes encontradas: {total}\n"
                f"Risco alto: {high}\n"
                f"Risco médio: {medium}\n"
                f"Risco baixo: {low}\n"
                f"Status: {wifi.get('status', 'N/A')}"
            )

        return None

    def analyze_network(self, prompt, network):

        if any(word in prompt for word in [
            "dispositivo", "devices", "hosts", "host"
        ]):
            devices = network.get("devices")

            if devices is not None:
                return f"Foram encontrados {devices} dispositivos na rede."

        if any(word in prompt for word in [
            "gateway", "roteador", "router"
        ]):
            gateway = network.get("gateway")

            if gateway:
                return f"Gateway identificado: {gateway}"

            return "Gateway não identificado durante o reconhecimento."

        if any(word in prompt for word in [
            "porta", "portas", "serviço", "servicos", "services"
        ]):
            ports = network.get("total_open_ports")

            if ports is not None:
                return f"Foram identificadas {ports} portas abertas."

        if any(word in prompt for word in [
            "status", "situação", "situacao"
        ]):
            status = network.get("status")

            if status:
                return f"Status do reconhecimento: {status}"

        if any(word in prompt for word in [
            "rede", "network", "analise", "análise"
        ]):
            return (
                "NETWORK RECON SUMMARY\n"
                f"Rede: {network.get('network', 'N/A')}\n"
                f"Dispositivos: {network.get('devices', 'N/A')}\n"
                f"Gateway: {network.get('gateway') or 'Não identificado'}\n"
                f"Portas abertas: {network.get('total_open_ports', 'N/A')}\n"
                f"Status: {network.get('status', 'N/A')}"
            )

        return None

    def system_info(self):

        return (
            f"Sistema: {platform.system()}\n"
            f"Arquitetura: {platform.machine()}\n"
            f"Python: {platform.python_version()}\n"
            f"Diretório: {os.getcwd()}"
        )

    def current_time(self):

        return datetime.now().strftime(
            "Horário local: %d/%m/%Y %H:%M:%S"
        )

    def help(self):

        return (
            "COMANDOS DISPONÍVEIS:\n"
            "- oi\n"
            "- system\n"
            "- hora\n"
            "- ajuda\n"
            "- Quantos dispositivos foram encontrados?\n"
            "- Qual é o gateway?\n"
            "- Quantas portas estão abertas?\n"
            "- Qual o status da rede?\n"
            "- Quantas redes Wi-Fi foram encontradas?\n"
            "- Existem redes abertas?\n"
            "- Existem redes com segurança fraca?\n"
            "- Quais redes possuem WPS?\n"
            "- Qual rede tem o sinal mais forte?\n"
            "- Quantos registros DNS foram encontrados?\n"
            "- Quais são os registros MX?\n"
            "- O domínio possui SPF?\n"
            "- O domínio possui DMARC?\n"
            "- Faça uma análise DNS."
        )
