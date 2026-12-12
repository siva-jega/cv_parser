from cv_parser.taxonomy import Skill, Taxonomy, load_taxonomy, tokenize


def names(matches):
    return [m.skill.name for m in matches]


def test_tokenize_keeps_symbols_that_belong_to_skill_names():
    assert tokenize("C++, C#, Node.js and .NET.") == ["C++", "C#", "Node.js", "and", ".NET"]


def test_bundled_taxonomy_loads():
    assert len(load_taxonomy()) > 18_000
    assert len(load_taxonomy(include_uncategorised=True)) > 36_000


def test_matches_single_and_multi_word_skills(resume_text):
    found = names(load_taxonomy().match(resume_text))
    for expected in ["Python", "C++", "Node.js", "Docker", "Kubernetes", "AWS Lambda", "Amazon S3", "Tableau"]:
        assert expected in found


def test_curated_aliases_resolve_to_canonical_names():
    found = names(load_taxonomy().match("Kafka, Redis, React and Power BI"))
    assert {"Apache Kafka", "Redis Database", "React.js", "Microsoft Power BI"} <= set(found)


def test_case_sensitive_aliases_ignore_ordinary_words():
    found = names(load_taxonomy().match("Quick to react; I excel at teamwork"))
    assert "React.js" not in found and "Microsoft Excel" not in found


def test_no_partial_word_matches():
    tax = Taxonomy([Skill("1", "Java", ("Languages",), False)])
    assert names(tax.match("I like JavaScript and Javanese coffee")) == []
    assert names(tax.match("Java, Spring")) == ["Java"]


def test_very_short_names_are_case_sensitive():
    tax = Taxonomy([Skill("r", "R", ("Languages",), False)])
    assert names(tax.match("Statistics in R and Python")) == ["R"]
    assert names(tax.match("for r in rows")) == []


def test_each_skill_reported_once_in_first_mention_order():
    tax = Taxonomy([Skill("a", "Docker", ("Ops",), False), Skill("b", "Python", ("Lang",), False)])
    matches = tax.match("Python, Docker, python again, DOCKER again")
    assert names(matches) == ["Python", "Docker"]
    assert matches[0].to_dict()["category"] == "Lang"
