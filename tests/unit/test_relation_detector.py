"""CommonsenseKnowledgeBase unit tests."""

from src.graph.relation_detector import CommonsenseKnowledgeBase


class TestCommonsenseKnowledgeBase:
    """Tests for commonsense action effects and feasibility."""

    def test_hastalan_effects(self):
        """The knowledge base should expose effects for 'hastalan'."""
        kb = CommonsenseKnowledgeBase()

        effects = kb.get_effects("hastalan")

        assert effects == ["hasta", "zayıf"]

    def test_hastalan_action_possibility(self):
        """'hastalan' should be considered a possible action by default."""
        kb = CommonsenseKnowledgeBase()

        is_possible, reason = kb.is_action_possible("hastalan", entity_states=[])

        assert is_possible is True
        assert reason is None
