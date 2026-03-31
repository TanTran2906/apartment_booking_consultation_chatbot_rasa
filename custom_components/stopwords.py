from typing import Any, Text, Dict, List
from rasa.engine.graph import GraphComponent, ExecutionContext
from rasa.engine.storage.resource import Resource
from rasa.engine.storage.storage import ModelStorage
from rasa.shared.nlu.training_data.message import Message
from rasa.shared.nlu.training_data.training_data import TrainingData
import os
from rasa.engine.recipes.default_recipe import DefaultV1Recipe


@DefaultV1Recipe.register(
    component_types=[
        DefaultV1Recipe.ComponentType.INTENT_CLASSIFIER
    ],  # Explicitly specify a component type
    is_trainable=False,
)
class CustomStopWordsRemover(GraphComponent):
    @staticmethod
    def get_default_config() -> Dict[Text, Any]:
        """Return default configuration for the component."""
        return {"stop_words_file": "custom_stopwords.txt", "case_sensitive": False}

    def __init__(self, config: Dict[Text, Any], is_trainable: bool = False) -> None:
        """Initialize the component."""
        self.is_trainable = is_trainable

        self.config = config
        self.stop_words = set()
        self.case_sensitive = self.config["case_sensitive"]
        self.load_stop_words()

    def load_stop_words(self) -> None:
        """Load custom stop words from file."""
        file_path = self.config["stop_words_file"]
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                self.stop_words = set(line.strip() for line in f)
                if not self.case_sensitive:
                    self.stop_words = {word.lower() for word in self.stop_words}

    def train(
        self,
        training_data: TrainingData,
        model_storage: ModelStorage,
        resource: Resource,
        execution_context: ExecutionContext,
    ) -> None:
        """Not needed for stop words removal."""
        pass

    def process(self, messages: List[Message]) -> List[Message]:
        """Remove stop words from tokens in messages."""
        for message in messages:
            tokens = message.get("tokens", [])

            if not self.case_sensitive:
                filtered_tokens = [
                    token
                    for token in tokens
                    if token.text.lower() not in self.stop_words
                ]
            else:
                filtered_tokens = [
                    token for token in tokens if token.text not in self.stop_words
                ]

            message.set("tokens", filtered_tokens)
        return messages

    def persist(self, resource: Resource, model_storage: ModelStorage) -> None:
        """Persist the stop words to the model storage."""
        with model_storage.write_to(resource) as path:
            stop_words_file = os.path.join(path, "stop_words.txt")
            with open(stop_words_file, "w", encoding="utf-8") as f:
                for word in sorted(self.stop_words):
                    f.write(word + "\n")
