from delta import Document, Stored, plan


def test_plan_splits_added_updated_skipped():
    new, changed, same = (Document(i, f"{i}.md", "text") for i in "123")
    stored = [Stored("d2", "2", "old-digest"), Stored("d3", "3", same.digest)]

    result = plan([new, changed, same], stored)

    assert result.added == [new]
    assert result.updated == [(changed, stored[0])]
    assert result.skipped == [same]
