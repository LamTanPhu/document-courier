from converter import slug, to_markdown
from models import Article

ARTICLE = Article(
    1,
    "Add a Video",
    "https://example.com/hc/en-us/articles/1-Add-a-Video",
    '<nav>menu</nav><h2>Steps</h2><p><a href="/hc/x">Link</a></p><pre><code>a = 1</code></pre>',
)


def test_slug():
    assert slug(ARTICLE) == "1-add-a-video"


def test_markdown_keeps_structure():
    result = to_markdown(ARTICLE)
    assert "Article URL: https://example.com" in result
    assert "## Steps" in result
    assert "[Link](/hc/x)" in result
    assert "```\na = 1\n```" in result
    assert "menu" not in result
