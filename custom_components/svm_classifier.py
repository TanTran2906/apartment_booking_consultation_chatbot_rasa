from typing import Any, Text, Dict, List, Optional
from rasa.engine.graph import GraphComponent, ExecutionContext
from rasa.engine.storage.resource import Resource
from rasa.engine.storage.storage import ModelStorage
from rasa.shared.nlu.training_data.message import Message
from rasa.shared.nlu.training_data.training_data import TrainingData
from sklearn.svm import SVC
from sklearn.model_selection import GridSearchCV
from sklearn.preprocessing import StandardScaler
import numpy as np
import pickle
import os


class SVMIntentClassifier(GraphComponent):
    """Custom SVM Intent Classifier with GridSearch"""

    @staticmethod
    def get_default_config() -> Dict[Text, Any]:
        """Return default configuration for the component."""
        return {
            "C": [1, 2, 5, 10, 20, 100],
            "kernels": ["linear", "rbf"],
            "max_cross_validation_folds": 5,
            "scoring_metric": "f1_weighted",
            "gamma": ["scale"],
            "class_weight": "balanced",
        }

    def __init__(self, config: Dict[Text, Any]) -> None:
        """Initialize the component."""
        self.config = config
        self.svm = None
        self.scaler = StandardScaler()

    def train(
        self,
        training_data: TrainingData,
        model_storage: ModelStorage,
        resource: Resource,
        execution_context: ExecutionContext,
    ) -> Optional[GraphComponent]:
        """Train the SVM classifier."""
        x = [example.get("text_features") for example in training_data.intent_examples]
        if not x:
            return None

        x = np.array(x)
        # Scale features
        x = self.scaler.fit_transform(x)

        y = [example.get("intent") for example in training_data.intent_examples]

        # Define parameter grid for GridSearch
        param_grid = {
            "C": self.config["C"],
            "kernel": self.config["kernels"],
            "gamma": self.config["gamma"],
            "class_weight": [self.config["class_weight"]],
        }

        # Initialize SVM with GridSearch
        svm = SVC(probability=True)
        self.svm = GridSearchCV(
            svm,
            param_grid,
            cv=self.config["max_cross_validation_folds"],
            scoring=self.config["scoring_metric"],
            n_jobs=-1,
        )

        # Train the model
        self.svm.fit(x, y)
        return self

    def process(self, messages: List[Message]) -> List[Message]:
        """Process incoming messages."""
        if not self.svm:
            return messages

        for message in messages:
            text_features = message.get("text_features")
            if not text_features:
                continue

            # Scale features using the same scaler
            X = self.scaler.transform([text_features])

            # Predict intent
            intent = {"name": self.svm.predict(X)[0]}
            intent_ranking = []

            # Get probabilities for all classes
            probabilities = self.svm.predict_proba(X)[0]
            for i, prob in enumerate(probabilities):
                intent_ranking.append(
                    {"name": self.svm.classes_[i], "confidence": prob}
                )

            # Sort by confidence
            intent_ranking = sorted(
                intent_ranking, key=lambda x: x["confidence"], reverse=True
            )

            # Set intent and ranking
            message.set("intent", intent, add_to_output=True)
            message.set("intent_ranking", intent_ranking, add_to_output=True)

        return messages

    def persist(
        self, resource: Resource, model_storage: ModelStorage
    ) -> Dict[str, str]:
        """Persist the trained model."""
        with model_storage.write_to(resource) as path:
            file_name = "svm_intent_classifier.pkl"
            full_path = os.path.join(path, file_name)

            with open(full_path, "wb") as f:
                pickle.dump({"svm": self.svm, "scaler": self.scaler}, f)

            return {"file": file_name}

    @classmethod
    def load(
        cls,
        meta: Dict[Text, Any],
        model_dir: Text,
        component_config: Dict[Text, Any] = None,
        **kwargs: Any
    ) -> "SVMIntentClassifier":
        """Load the trained model."""
        file_name = meta.get("file")
        path = os.path.join(model_dir, file_name)

        if not os.path.exists(path):
            return cls(component_config)

        with open(path, "rb") as f:
            loaded = pickle.load(f)

        component = cls(component_config)
        component.svm = loaded["svm"]
        component.scaler = loaded["scaler"]

        return component
