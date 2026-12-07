"""Testes de integração offline do fluxo CLI e auditoria de logs."""

from pathlib import Path
from unittest.mock import MagicMock
from google.genai import errors
import pytest

import main


def test_cli_fluxo_completo_sucesso_e_log_sem_segredos(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    chave_secreta = "AIzaSy-CHAVE-SECRETA-NAO-LOGAR"
    nota_usuario = "anotacao sensivel sobre criptografia assimetrica RSA"
    log_file = tmp_path / "logs" / "app.log"

    monkeypatch.setattr("src.config.load_dotenv", lambda **_: False)
    monkeypatch.setenv("GEMINI_API_KEY", chave_secreta)
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

    fake_sdk = MagicMock()
    fake_sdk.models.generate_content.return_value = MagicMock(
        text="## 1. Conceitos-chave\n- RSA\n\n## 2. Explicações simplificadas\n- Usa duas chaves.\n\n## 3. Perguntas de revisão\n1. O que é chave pública?"
    )
    monkeypatch.setattr("src.llm_client.genai.Client", lambda api_key: fake_sdk)

    exit_code = main.run_cli(input_fn=lambda _: nota_usuario, log_path=log_file)

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "RESUMO ACADÊMICO ESTRUTURADO" in captured.out
    assert "## 1. Conceitos-chave" in captured.out
    assert captured.err == ""

    log_content = log_file.read_text(encoding="utf-8")
    assert "etapa=execucao status=sucesso" in log_content
    assert "etapa=chamada_llm status=sucesso" in log_content
    assert chave_secreta not in log_content
    assert nota_usuario not in log_content


def test_cli_rejeita_entrada_vazia_sem_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = tmp_path / "app.log"
    exit_code = main.run_cli(input_fn=lambda _: "   ", log_path=log_file)
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "[Aviso]" in captured.err
    assert "Traceback" not in captured.err


def test_cli_trata_credencial_ausente_sem_traceback(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr("src.config.load_dotenv", lambda **_: False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    log_file = tmp_path / "app.log"

    exit_code = main.run_cli(input_fn=lambda _: "notas de biologia celular", log_path=log_file)
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "GEMINI_API_KEY" in captured.err
    assert "Traceback" not in captured.err


def test_cli_trata_credencial_invalida_e_timeout(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr("src.config.load_dotenv", lambda **_: False)
    monkeypatch.setenv("GEMINI_API_KEY", "chave-invalida")

    fake_sdk = MagicMock()
    fake_sdk.models.generate_content.side_effect = errors.APIError(
        400, {"error": {"status": "INVALID_ARGUMENT", "message": "API_KEY_INVALID"}}
    )
    monkeypatch.setattr("src.llm_client.genai.Client", lambda api_key: fake_sdk)

    exit_auth = main.run_cli(input_fn=lambda _: "notas de calculo", log_path=tmp_path / "auth.log")
    err_auth = capsys.readouterr().err
    assert exit_auth == 1
    assert "Falha de autenticação" in err_auth
    assert "Traceback" not in err_auth

    fake_sdk.models.generate_content.side_effect = TimeoutError("timeout")
    exit_timeout = main.run_cli(input_fn=lambda _: "notas de calculo", log_path=tmp_path / "net.log")
    err_timeout = capsys.readouterr().err
    assert exit_timeout == 1
    assert "tempo limite excedido" in err_timeout
    assert "Traceback" not in err_timeout
