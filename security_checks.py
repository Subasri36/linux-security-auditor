import platform
import subprocess
import shutil


def check_system_info():
    """Collect basic system information."""

    details = {
        "Operating System": platform.system(),
        "OS Version": platform.version(),
        "Architecture": platform.machine(),
        "Hostname": platform.node(),
        "Python Version": platform.python_version()
    }

    return {
        "check": "System Information",
        "status": "INFO",
        "details": details
    }


def check_firewall():
    """Check firewall status on Windows or Linux."""

    system = platform.system()

    try:
        # Windows firewall check
        if system == "Windows":

            command = [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-NetFirewallProfile | Select-Object -ExpandProperty Enabled"
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=15
            )

            if result.returncode == 0:

                states = [
                    line.strip().lower()
                    for line in result.stdout.splitlines()
                    if line.strip().lower() in ("true", "false")
                ]

                if len(states) >= 3 and all(state == "true" for state in states):
                    status = "PASS"
                    message = (
                        "Windows Firewall is enabled for "
                        "Domain, Private and Public profiles."
                    )

                elif any(state == "true" for state in states):
                    status = "WARNING"
                    message = (
                        "Windows Firewall is enabled for some profiles "
                        "but not all profiles."
                    )

                elif states and all(state == "false" for state in states):
                    status = "FAIL"
                    message = "Windows Firewall is disabled for all profiles."

                else:
                    status = "UNKNOWN"
                    message = "Could not determine firewall status."

            else:
                status = "UNKNOWN"
                message = result.stderr.strip() or "Firewall command failed."

        # Linux firewall check
        elif system == "Linux":

            if shutil.which("ufw"):
                result = subprocess.run(
                    ["ufw", "status"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                output = result.stdout.lower()

                if "status: active" in output:
                    status = "PASS"
                    message = "UFW firewall is active."

                elif "status: inactive" in output:
                    status = "FAIL"
                    message = "UFW firewall is inactive."

                else:
                    status = "UNKNOWN"
                    message = "Could not determine UFW status."

            elif shutil.which("firewall-cmd"):
                result = subprocess.run(
                    ["firewall-cmd", "--state"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                if result.stdout.strip().lower() == "running":
                    status = "PASS"
                    message = "Firewalld service is running."
                else:
                    status = "FAIL"
                    message = "Firewalld service is not running."

            elif shutil.which("iptables"):
                result = subprocess.run(
                    ["iptables", "-L"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                if result.returncode == 0:
                    status = "INFO"
                    message = (
                        "IPTables is available. "
                        "Review its rules to verify firewall protection."
                    )
                else:
                    status = "UNKNOWN"
                    message = "Could not inspect IPTables rules."

            else:
                status = "UNKNOWN"
                message = "No supported firewall tool was detected."

        else:
            status = "UNKNOWN"
            message = f"Firewall check is not supported on {system}."

    except subprocess.TimeoutExpired:
        status = "UNKNOWN"
        message = "Firewall check timed out."

    except Exception as error:
        status = "UNKNOWN"
        message = f"Firewall check failed: {error}"

    return {
        "check": "Firewall Status",
        "status": status,
        "details": message
    }

def check_antivirus():
    """Check Microsoft Defender antivirus status on Windows."""

    system = platform.system()

    if system != "Windows":
        return {
            "check": "Antivirus Status",
            "status": "UNKNOWN",
            "details": "Automatic antivirus detection is currently supported on Windows only."
        }

    command = [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-MpComputerStatus | Select-Object -Property AntivirusEnabled, RealTimeProtectionEnabled | ConvertTo-Json -Compress"
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode != 0:
            return {
                "check": "Antivirus Status",
                "status": "UNKNOWN",
                "details": result.stderr.strip() or "Could not access Microsoft Defender status."
            }

        import json

        data = json.loads(result.stdout)

        antivirus_enabled = data.get("AntivirusEnabled", False)
        realtime_enabled = data.get("RealTimeProtectionEnabled", False)

        if antivirus_enabled and realtime_enabled:
            status = "PASS"
            message = "Microsoft Defender antivirus and real-time protection are enabled."

        elif antivirus_enabled:
            status = "WARNING"
            message = "Antivirus is enabled, but real-time protection is disabled."

        else:
            status = "FAIL"
            message = "Microsoft Defender antivirus is disabled."

        return {
            "check": "Antivirus Status",
            "status": status,
            "details": message
        }

    except subprocess.TimeoutExpired:
        return {
            "check": "Antivirus Status",
            "status": "UNKNOWN",
            "details": "Antivirus check timed out."
        }

    except Exception as error:
        return {
            "check": "Antivirus Status",
            "status": "UNKNOWN",
            "details": f"Antivirus check failed: {error}"
        }
    
def run_all_checks():
    """Run all available security checks."""

    results = []

    results.append(check_system_info())
    results.append(check_firewall())
    results.append(check_antivirus())

    return results