import socket

hostname = "generativelanguage.googleapis.com"
try:
    print(f"Probando resolución DNS para {hostname}...")
    ip = socket.gethostbyname(hostname)
    print(f"¡Éxito! {hostname} se resolvió a la IP: {ip}")
    print("Tu conexión a los servidores de Google AI Studio está activa.")
except socket.gaierror as e:
    print(f"\n❌ Error de conexión: {e}")
    print("\nNo se pudo resolver el nombre del servidor. Esto suele deberse a:")
    print("1. No tienes conexión a Internet activa en tu computadora.")
    print("2. Hay un problema temporal con tu servidor DNS.")
    print("3. Estás usando un firewall, VPN o proxy que bloquea la conexión a Google.")
