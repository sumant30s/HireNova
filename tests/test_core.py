from app.core import compare_skills, extract_skills


def test_skill_extraction_respects_word_boundaries():
    assert extract_skills('Python, FastAPI, SQL and MCP') == ['Python', 'FastAPI', 'SQL', 'MCP']
    assert extract_skills('noSQL database and gittar') == []


def test_job_comparison_reports_gaps():
    result = compare_skills('Python, Redis, Docker', ['python', 'Docker'])
    assert result['matched'] == ['Python', 'Docker']
    assert result['not_demonstrated'] == ['Redis']
    assert result['coverage_percent'] == 67


def test_empty_job_vocabulary_has_no_fake_score():
    assert compare_skills('We value creativity', ['Python'])['coverage_percent'] is None


def test_alias_normalization():
    assert extract_skills('RESTful API and large language models') == ['REST APIs', 'LLMs']
