from typing import Any, Text, Dict, List
from rasa.engine.graph import GraphComponent, ExecutionContext
from rasa.engine.storage.resource import Resource
from rasa.engine.storage.storage import ModelStorage
from rasa.shared.nlu.training_data.message import Message
from rasa.shared.nlu.training_data.training_data import TrainingData
import json
import os

from rasa.engine.recipes.default_recipe import DefaultV1Recipe


@DefaultV1Recipe.register(
    component_types=[DefaultV1Recipe.ComponentType.INTENT_CLASSIFIER],
    is_trainable=False,
)
class ContractionExpander(GraphComponent):
    @staticmethod
    def get_default_config() -> Dict[Text, Any]:
        """Return default configuration for the component."""
        return {"contraction_mapping": "english_contractions.json"}

    def __init__(self, config: Dict[Text, Any], is_trainable: bool = False) -> None:
        """Initialize the component."""
        self.is_trainable = is_trainable
        self.config = config
        self.contractions = {}
        self.load_contractions()

    def load_contractions(self) -> None:
        """Load contraction mapping from JSON file."""
        file_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "data",
            "resources",
            "contractions",
            self.config["contraction_mapping"],
        )
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                self.contractions = json.load(f)
        else:
            print(f"Warning: {file_path} not found. Using empty contraction mapping.")

    def train(
        self,
        training_data: TrainingData,
        model_storage: ModelStorage,
        resource: Resource,
        execution_context: ExecutionContext,
    ) -> None:
        """Not needed for contraction expansion."""
        pass

    def process(self, messages: List[Message]) -> List[Message]:
        """Expand contractions in the text of messages."""
        for message in messages:
            if not message.get("text"):
                continue

            text = message.get("text")
            words = text.split()
            expanded_words = []

            for word in words:
                # Check for contractions
                lower_word = word.lower()
                if lower_word in self.contractions:
                    if word.isupper():
                        expanded_words.append(self.contractions[lower_word].upper())
                    elif word.istitle():
                        expanded_words.append(self.contractions[lower_word].title())
                    else:
                        expanded_words.append(self.contractions[lower_word])
                else:
                    expanded_words.append(word)

            expanded_text = " ".join(expanded_words)
            message.set("text", expanded_text)

        return messages

    def persist(self, resource: Resource, model_storage: ModelStorage) -> None:
        """Persist the contraction mapping."""
        # Sử dụng phương thức được khuyến nghị
        with model_storage.write_to(resource) as path:
            contractions_file = os.path.join(path, "contractions.json")
            with open(contractions_file, "w", encoding="utf-8") as f:
                json.dump(self.contractions, f, indent=2)
