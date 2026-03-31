from rasa.core.channels.channel import (
    InputChannel,
    CollectingOutputChannel,
    UserMessage,
)
from sanic import Blueprint, response
from typing import Text, Dict, Any, Optional, Callable, Awaitable


class MyIO(InputChannel):
    def name(self) -> Text:
        return "myio"

    def blueprint(
        self, on_new_message: Callable[[UserMessage], Awaitable[None]]
    ) -> Blueprint:
        # Khởi tạo Blueprint đúng cách
        custom_webhook = Blueprint(
            "custom_webhook_{}".format(type(self).__name__),
            __name__,
        )

        # Đảm bảo routes được định nghĩa đúng
        @custom_webhook.route("/", methods=["GET"])
        async def health(request) -> response.HTTPResponse:
            return response.json({"status": "ok"})

        @custom_webhook.route("/webhook", methods=["POST"])
        async def receive(request) -> response.HTTPResponse:
            sender_id = request.json.get("sender")
            text = request.json.get("message")
            metadata = self.get_metadata(request)

            collector = CollectingOutputChannel()
            await on_new_message(
                UserMessage(
                    text,
                    collector,
                    sender_id,
                    input_channel=self.name(),
                    metadata=metadata,
                )
            )

            return response.json(collector.messages)

        # Đảm bảo trả về Blueprint
        return custom_webhook

    def get_metadata(self, request) -> Optional[Dict[Text, Any]]:
        """Trích xuất metadata từ yêu cầu."""
        return request.json.get("metadata", {})
