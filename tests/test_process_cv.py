import json

def test_parse_cv_with_mock_llm(monkeypatch):

    monkeypatch.setenv("OLLAMA_HOST", "http://fake-host")

    fake_response = json.dumps({
        "profile": "Software engineer",
        "skills": ["Python", "AI"],
        "experience": [],
        "education": [],
        "languages": [],
    })

    def mock_llm(*args, **kwargs):
        return fake_response

    monkeypatch.setattr("app.parser.call_llm", mock_llm)

    from app.parser import parse_cv  # 👈 importa después del patch

    text = "John Doe CV text"

    result = parse_cv(text)

    assert result["profile"] == "Software engineer"
    assert "Python" in result["skills"]
    assert "AI" in result["skills"]
    