import os
import time
import socket
import shutil
import pytest
import requests
from subprocess import Popen, PIPE, TimeoutExpired
from pathlib import Path
from uuid import uuid4

from ru.hse.client.Client import Client


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_server(process, url: str, timeout_s: float = 15.0) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Java server exited with code {process.returncode}")
        try:
            response = requests.get(url, timeout=0.5)
            if response.ok and response.text.startswith("Server is online."):
                return
        except requests.RequestException:
            pass
        time.sleep(0.1)
    raise RuntimeError(f"Java server is not ready at {url}")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield server_url
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        java = shutil.which("java")
        if java is None:
            raise RuntimeError("Java is required for system tests")
        port = _free_port()
        url = f"http://127.0.0.1:{port}"
        process = Popen(
            [java, "-jar", jar_path.name, str(port)],
            cwd=str(server_dir),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )
        try:
            _wait_server(process, url)
            yield url
        finally:
            if process.stdin and process.poll() is None:
                try:
                    process.stdin.write("stop\n")
                    process.stdin.flush()
                except BrokenPipeError:
                    process.terminate()
            try:
                process.wait(timeout=5)
            except TimeoutExpired:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except TimeoutExpired:
                    process.kill()
                    process.wait()
            for stream in (process.stdin, process.stdout, process.stderr):
                if stream is not None:
                    stream.close()

    @pytest.fixture(autouse=True)
    def client_for_test(self, server_for_tests):
        self.client = Client(server_for_tests, None)

    def test_client_register_success(self):
        #arrange
        rand_value = uuid4().hex[:20]
        login = f"loginRegisterCorrect_{rand_value}"

        #act
        account = self.client.register(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        #arrange
        rand_value = uuid4().hex[:20]
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        #act
        account = self.client.login(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)