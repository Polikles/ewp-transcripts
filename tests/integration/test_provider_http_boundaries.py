"""Real loopback HTTP exercises adapters without paid providers, media or credentials."""

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from ewp_transcripts import (
    lm_studio_adapter,
    openrouter_adapter,
    translation_lm_studio,
    translation_openrouter,
    web_corrections,
    web_translations,
)
from ewp_transcripts.domain.errors import ApplicationError, TranslationProviderUnavailableError

pytestmark = pytest.mark.integration


def test_real_redirect_is_refused_before_a_second_request_and_normal_json_still_works():
    paths = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            paths.append(self.path)
            if self.path == "/redirect":
                self.send_response(302)
                self.send_header("Location", "/capture")
                self.end_headers()
            else:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"data": {}}')

        do_POST = do_GET

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    headers = {"Authorization": "Bearer synthetic-not-a-real-key"}
    try:
        for adapter in (
            openrouter_adapter,
            translation_openrouter,
            lm_studio_adapter,
            translation_lm_studio,
        ):
            with pytest.raises(ApplicationError) as error:
                adapter._urllib_transport(base + "/redirect", headers, b"{}", 2)
            assert "synthetic-not-a-real-key" not in str(error.value)
            assert adapter._urllib_transport(base + "/ok", headers, b"{}", 2) == {"data": {}}
        with pytest.raises(web_corrections.GuiCorrectionError):
            web_corrections._read_provider_document(base + "/redirect", headers)
        with pytest.raises(web_translations.GuiTranslationError):
            web_translations._read_provider_document(base + "/redirect", headers)
        with pytest.raises(TranslationProviderUnavailableError):
            translation_lm_studio._urllib_get_transport(base + "/redirect", 2)
        assert "/capture" not in paths
        assert paths.count("/redirect") == 7
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
