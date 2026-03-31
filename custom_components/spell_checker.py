from typing import Any, Text, Dict, List, Optional, Type
from rasa.engine.graph import GraphComponent, ExecutionContext
from rasa.engine.recipes.default_recipe import DefaultV1Recipe
from rasa.engine.storage.resource import Resource
from rasa.engine.storage.storage import ModelStorage
from rasa.shared.nlu.training_data.message import Message
from rasa.shared.nlu.training_data.training_data import TrainingData
from rasa.engine.recipes.default_recipe import DefaultV1Recipe
from textblob import TextBlob
import enchant


@DefaultV1Recipe.register(
    component_types=[
        DefaultV1Recipe.ComponentType.INTENT_CLASSIFIER
    ],  # Explicitly specify a component type
    is_trainable=False,
)
class SpellCheckerCustomComponent(GraphComponent):
    """Custom Spell Checker Component"""

    def __init__(
        self,
        config: Dict[Text, Any],
        model_storage: ModelStorage,
        resource: Resource,
        is_trainable: bool = False,
    ) -> None:
        self.is_trainable = is_trainable
        self.config = config
        self.dictionary = enchant.Dict(config.get("dictionary", "en_US"))
        self.threshold = config.get("confidence_threshold", 0.8)
        self.model_storage = model_storage
        self.resource = resource

    @classmethod
    def create(
        cls,
        config: Dict[Text, Any],
        model_storage: ModelStorage,
        resource: Resource,
        execution_context: ExecutionContext,
    ) -> "SpellCheckerCustomComponent":
        return cls(config, model_storage, resource)

    def process(self, messages: List[Message]) -> List[Message]:
        """Perform spell checking and correction on incoming messages."""
        for message in messages:
            text = message.get("text", "")
            if text:
                corrected_text = self._correct_text(text)
                message.set("text", corrected_text, add_to_output=True)
        return messages

    def _correct_text(self, text: str) -> str:
        """Spell check and correct the given text."""
        # Step 1: Initial correction using TextBlob
        blob = TextBlob(text)
        corrected_text = str(blob.correct())

        # Step 2: Validate and refine with PyEnchant
        words = corrected_text.split()
        final_words = []
        for word in words:
            if not self.dictionary.check(word):
                suggestions = self.dictionary.suggest(word)
                if suggestions:
                    similarity = self._calculate_similarity(word, suggestions[0])
                    if similarity > self.threshold:
                        final_words.append(suggestions[0])
                        continue
            final_words.append(word)

        return " ".join(final_words)

    @staticmethod
    def _calculate_similarity(word1: str, word2: str) -> float:
        """Calculate similarity between two words using Levenshtein distance."""
        from difflib import SequenceMatcher

        return SequenceMatcher(None, word1, word2).ratio()

    def persist(self) -> None:
        """No need to persist anything for this component."""
        pass
