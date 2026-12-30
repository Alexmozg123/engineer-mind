#!/usr/bin/env python3
"""
EN: Runs the official ChatGPT login inside a one-off Docker container.
    Forwards published port 1456 to the login listener on container loopback
    port 1455. Publish it on host 127.0.0.1:1455 only, then remove the container.

RU: Запускает официальный вход ChatGPT в одноразовом Docker-контейнере.
    Перенаправляет порт 1456 в loopback-слушатель входа на порту 1455.
    Публиковать только на 127.0.0.1:1455 хоста; после входа удалить контейнер.
"""
import socket
import socketserver
import subprocess
import threading

class CallbackRelay(socketserver.BaseRequestHandler):
    """
    EN: Relays a single OAuth callback without logging its URL or contents.
    RU: Передаёт OAuth callback, не записывая его URL и содержимое в журнал.
    """
    def handle(self):
        with socket.create_connection(('127.0.0.1', 1455), timeout=10) as upstream:
            def copy(source, destination):
                try:
                    while data := source.recv(65536):
                        destination.sendall(data)
                except OSError:
                    pass
                finally:
                    try:
                        destination.shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
            worker = threading.Thread(target=copy, args=(self.request, upstream), daemon=True)
            worker.start()
            copy(upstream, self.request)
            worker.join(timeout=5)

if __name__ == '__main__':
    with socketserver.ThreadingTCPServer(('0.0.0.0', 1456), CallbackRelay) as relay:
        relay.daemon_threads = True
        threading.Thread(target=relay.serve_forever, daemon=True).start()
        try:
            result = subprocess.run(['hindsight-admin', 'chatgpt', 'login', '--no-browser', '--enable-plan-usage'], check=False)
        finally:
            relay.shutdown()
        raise SystemExit(result.returncode)
