import json
import threading
import urllib.error
import urllib.request

import pytest

from ragpipe.server import serve


@pytest.fixture
def url():
    s = serve("examples/handbook", 0)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_port}"
    s.shutdown()


def post(url, body):
    return json.load(urllib.request.urlopen(urllib.request.Request(url + "/ask", body, method="POST")))


def test_ask(url):
    a = post(url, b'{"question": "What does the hostel rent cost?"}')
    assert "9,000" in a["answer"] and a["sources"][0]["file"] == "hostel.md"


@pytest.mark.parametrize("body", [b"", b"[]", b'{"question": " "}', b"no json"])
def test_bad_questions(url, body):
    with pytest.raises(urllib.error.HTTPError) as e:
        post(url, body)
    assert e.value.code == 400


def test_health(url):
    assert json.load(urllib.request.urlopen(url + "/health"))["chunks"] > 5
