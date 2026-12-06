"""Exceções de domínio para tratamento controlado de erros no ResumoSmart."""


class ResumoSmartError(Exception):
    """Erro base da aplicação com mensagem amigável para o usuário."""


class ValidationError(ResumoSmartError):
    """Erro disparado quando a entrada do usuário é inválida ou vazia."""


class ConfigurationError(ResumoSmartError):
    """Erro disparado quando a configuração ou credencial está ausente/inválida."""


class AuthenticationError(ResumoSmartError):
    """Erro disparado quando a API rejeita a credencial fornecida."""


class LLMCommunicationError(ResumoSmartError):
    """Erro disparado em falhas de comunicação, timeout ou resposta inesperada."""
