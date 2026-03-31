# This files contains your custom actions which can be used to run
# custom Python code.
#
# See this guide on how to implement these action:
# https://rasa.com/docs/rasa/custom-actions


# This is a simple example for a custom action which utters "Hello World!"


from typing import Any, Text, Dict, List, Optional

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
from rasa_sdk.events import UserUtteranceReverted
import requests
import json


# Kế thừa từ lớp Action của Rasa
class ActionProvideHotelAddress(Action):
    # Tên này được sử dụng trong tệp domain.yml hoặc các kịch bản (stories.yml hoặc rules.yml) để gọi hành động.
    def name(self) -> Text:
        return "action_provide_hotel_address"

    # dispatcher: CollectingDispatcher : gửi thông điệp phản hồi lại người dùng
    # tracker: Tracker
    # Chứa toàn bộ thông tin về cuộc hội thoại hiện tại, bao gồm các intent, entity, và slot mà chatbot đã nhận diện.
    # domain: Dict[Text, Any]: Chứa các thông tin cấu hình trong tệp domain.yml bao gồm intent, entity, và slot.
    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        address = "123 Mountain View Road, Pine Forest, Nature State 12345"
        dispatcher.utter_message(text=f"Our hotel address is: {address}")
        return (
            []
        )  # Vì không có trạng thái nào thay đổi (slot, intent, v.v.), hàm trả về một danh sách rỗng.


class ActionProvideHotelContact(Action):
    def name(self) -> Text:
        return "action_provide_hotel_contact"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        phone_number = "+1-234-567-890"
        email_address = "info@pineforesthotel.com"
        message = (
            f"You can contact the hotel using the following information:\n"
            f"- Phone: {phone_number}\n"
            f"- Email: {email_address}"
        )
        dispatcher.utter_message(text=message)
        return []


class ActionExplainHotelPolicy(Action):
    def name(self) -> Text:
        return "action_explain_hotel_policy"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Lấy thông tin về policy_type từ các entities đã nhận diện
        policy_type = next(tracker.get_latest_entity_values("policy_type"), None)

        # Từ điển chứa thông tin chi tiết về từng chính sách
        policy_info = {
            "cancellation": "Our cancellation policy allows free cancellation up to 24 hours before check-in. After that, a fee may apply.",
            "refund": "Refunds are processed within 7-10 business days depending on the payment method.",
            "check-in": "Check-in time starts from 2:00 PM. Early check-in is subject to availability.",
            "check-out": "Check-out time is until 11:00 AM. Late check-out may incur additional charges.",
            "reservation": "Reservations must be guaranteed with a valid credit card. Non-guaranteed reservations may be canceled.",
            "deposit": "A security deposit of $100 is required at check-in and is refundable upon check-out.",
            "no-show": "If you do not arrive by midnight on the check-in date, your booking will be marked as a no-show.",
            "smoking": "We are a non-smoking hotel. A cleaning fee will be charged for violations.",
            "pets": "Pets are allowed.",
            "parking": "Complimentary parking is available for guests. Reservations for parking are not required.",
            "privacy": "Your privacy is important to us. We do not share guest information with third parties.",
            "meal inclusion": "Some room rates include breakfast. Check the rate details for more information.",
            "non-refundable": "Non-refundable reservations cannot be canceled or refunded under any circumstances.",
            "extended stay": "Please contact us for details.",
            "lost and found": "Lost items will be kept for 30 days. Guests must provide detailed information to retrieve lost items.",
            "damages": "Guests are responsible for any damage caused to the property. Charges may apply for repairs or replacements.",
            "room change": "Room changes can be made if available but may incur additional charges.",
            "age restrictions": "Guests must be 18 or older to check in. Children must be accompanied by an adult.",
            "noise": "Guests are expected to maintain noise levels at a minimum after 10:00 PM. Failure to do so may result in charges.",
            "outside food": "Guests are allowed to bring outside food, and cooking inside the room is permitted.",
            "wedding booking": "Wedding bookings are not accepted for cabins, as our facilities are not suitable for large events.",
            "event booking": "Cabins are not suitable for large events. For event bookings, please contact us for specific venue arrangements.",
            "early breakfast": "Early breakfast can be arranged upon request. Please notify us in advance.",
            "Wi-Fi usage": "Complimentary Wi-Fi is available in all cabins and common areas.",
            "gym usage": "Guests have access to the gym from 6:00 AM to 10:00 PM.",
            "room cleanliness": "Rooms are cleaned daily or upon request. Guests are encouraged to notify us for any specific cleaning needs.",
            "room decoration": "Room decorations are not permitted. However, special arrangements can be made for events with prior notice.",
            "special arrangements": "Special requests, such as birthday celebrations or special occasions, should be made at least 24 hours in advance.",
            "extra guests": "Extra guests are allowed in the room for an additional fee. Maximum capacity per room applies.",
        }

        if policy_type and policy_type in policy_info:
            # Trả lời với thông tin cụ thể về policy_type
            response = policy_info[policy_type]
        else:
            # Trả lời chung chung nếu không xác định được policy_type
            response = (
                "Our hotel has various policies regarding check-in, cancellation, pets, and more. "
                "Could you please specify which policy you would like to know about?"
            )

        dispatcher.utter_message(text=response)
        return []


class ActionListDiscounts(Action):
    def name(self) -> Text:
        return "action_list_discounts"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Phản hồi thông tin giảm giá cố định
        message = (
            "Our hotel offers a discount ranging from 5% to 20% depending on the booking duration and package. "
            "Please contact us for more details."
        )

        # Gửi phản hồi đến người dùng
        dispatcher.utter_message(text=message)
        return []


class ActionExplainLateCheckin(Action):
    def name(self) -> Text:
        return "action_explain_late_checkin"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Lấy giá trị của entity "checkin_time" (nếu có)
        checkin_time = next(tracker.get_latest_entity_values("checkin_time"), None)

        # Phản hồi thông tin về late check-in
        if checkin_time:
            message = (
                f"Yes, late check-ins are allowed. If you arrive after {checkin_time}, please notify us in advance to ensure your room is held. "
                "There may be a late check-in fee depending on the time of arrival."
            )
        else:
            message = (
                "Yes, late check-ins are allowed. Please notify us in advance if you plan to arrive after regular check-in hours. "
                "There may be a late check-in fee depending on the time of arrival."
            )

        # Gửi phản hồi đến người dùng
        dispatcher.utter_message(text=message)
        return []


class ActionHandleComplaint(Action):
    def name(self) -> Text:
        return "action_handle_complaint"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Lấy giá trị của entity "issue" (nếu có)
        issue = next(tracker.get_latest_entity_values("issue"), None)

        # Xử lý phản hồi
        if issue:
            message = (
                f"Thank you for bringing the issue regarding '{issue}' to our attention. "
                "We sincerely apologize for the inconvenience. Your complaint has been noted, "
                "and our team will address it as soon as possible. "
                "Is there anything else we can assist you with?"
            )
        else:
            message = (
                "Thank you for letting us know about your concerns. "
                "We apologize for any inconvenience caused and assure you that your complaint has been recorded. "
                "Could you please provide more details about the issue to help us resolve it more effectively?"
            )

        # Gửi phản hồi tới người dùng
        dispatcher.utter_message(text=message)
        return []


class ActionHandlePaymentMethods(Action):
    def name(self) -> Text:
        return "action_handle_payment_methods"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Dict[Text, Any],
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Chỉ có hai phương thức thanh toán được hỗ trợ
        payment_methods = ["PayPal", "Direct payment upon check-in"]

        # Tạo câu trả lời
        response = (
            "The hotel accepts the following payment methods:\n"
            f"- {', and '.join(payment_methods)}.\n"
            "If you have any questions about payments, feel free to ask!"
        )

        # Gửi phản hồi
        dispatcher.utter_message(text=response)
        return []


class ActionExplainServiceInclusions(Action):
    def name(self) -> Text:
        return "action_explain_service_inclusions"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        # Lấy thực thể 'service_type' từ tracker
        service_type = next(tracker.get_latest_entity_values("service_type"), None)

        # Tùy chỉnh phản hồi dựa trên dịch vụ được hỏi
        if service_type:
            if service_type.lower() in ["breakfast", "dinner", "meals"]:
                response = "Breakfast is included with the booking. Dinner or other meals may depend on your package. Please confirm at the reception."
            elif service_type.lower() in ["wifi", "internet"]:
                response = "Wi-Fi is included in all bookings and available in all rooms and common areas."
            elif service_type.lower() in ["airport transfer", "shuttle services"]:
                response = "Airport transfers are not included but can be arranged at an additional cost. Let us know if you need assistance."
            elif service_type.lower() in ["parking"]:
                response = "Free parking is available for all guests during their stay."
            elif service_type.lower() in ["gym", "fitness center"]:
                response = (
                    "Access to the fitness center is complimentary for all guests."
                )
            elif service_type.lower() in ["spa", "laundry"]:
                response = (
                    "Spa and laundry services are available at an additional charge."
                )
            else:
                response = f"Unfortunately, I do not have specific information about {service_type}. Please contact the reception for more details."
        else:
            # Trường hợp không có thực thể nào được nhận diện
            response = (
                "The services included in your booking are:\n"
                "- Complimentary breakfast\n"
                "- Free Wi-Fi\n"
                "- Daily housekeeping\n"
                "- Access to the fitness center\n"
                "For additional services, please contact the reception."
            )

        # Gửi phản hồi
        dispatcher.utter_message(text=response)
        return []


class ActionListHotelFacilities(Action):
    def name(self) -> Text:
        return "action_list_hotel_facilities"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        # Danh sách tiện nghi chung của khách sạn
        facilities = {
            "swimming pool": "Our hotel has an outdoor rooftop swimming pool with stunning views.",
            "restaurant": "We have an on-site restaurant offering international and local cuisine.",
            "gym": "Our fully equipped fitness center!.",
            "spa": "Relax at our wellness center with spa treatments and a sauna.",
            "parking": "Complimentary parking is available for all guests.",
            "Wi-Fi": "High-speed Wi-Fi is available throughout the hotel.",
            "room service": "Room service is available 24/7.",
            "laundry": "Laundry and dry cleaning services are provided upon request.",
            "kids' play area": "A dedicated play area is available for families with children.",
            "airport shuttle": "We offer airport shuttle services for your convenience.",
            "bar": "Our lounge bar serves a variety of drinks and cocktails.",
            "private beach": "Enjoy our private beach with exclusive access for guests.",
        }

        # Phân tích intent để trả về thông tin cụ thể
        user_message = tracker.latest_message.get("text", "").lower()

        matched_facility = None
        for facility, description in facilities.items():
            if facility in user_message:
                matched_facility = description
                break

        if matched_facility:
            response = matched_facility
        else:
            # Trả về danh sách chung nếu không có tiện nghi cụ thể được hỏi
            response = (
                "Here are some of the facilities available at our hotel:\n"
                "- Swimming pool\n"
                "- On-site restaurant\n"
                "- Fitness center\n"
                "- Spa and wellness center\n"
                "- Free parking\n"
                "- Complimentary Wi-Fi\n"
                "- 24/7 room service\n"
                "- Kids' play area\n"
                "- Airport shuttle service\n"
                "For more details, feel free to ask!"
            )

        # Gửi phản hồi đến người dùng
        dispatcher.utter_message(text=response)
        return []


class ActionHelp(Action):
    def name(self) -> Text:
        return "action_help"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ):
        # Send a general message to contact support directly
        dispatcher.utter_message(
            text="If you have any questions or need further assistance, please contact us directly at: \nPhone: +1-234-567-890 \nEmail: info@pineforesthotel.com"
        )

        return []


# class ActionSearchCabin(Action):
#     def name(self) -> Text:
#         return "action_search_cabin"
#
#     def run(
#         self,
#         dispatcher: CollectingDispatcher,
#         tracker: Tracker,
#         domain: Dict[Text, Any],
#     ) -> List[Dict[Text, Any]]:
#
#         try:
#             # Fetch data from backend API
#             print("Fetching cabin data from backend...")
#             response = requests.get("http://localhost:5000/api/cabins")
#             response.raise_for_status()  # Kiểm tra lỗi HTTP, ném ngoại lệ nếu API không phản hồi thành công.
#             cabins = response.json()
#
#             print(f"Fetched {len(cabins)} cabins from the API.")
#             # print(f"Fetched cabins: {cabins}")
#
#             # Lọc cabins, ở đây chỉ kiểm tra giá trị 'price' nếu cần
#             available_cabins = [
#                 {
#                     "name": cabin["name"],
#                     "price": cabin["regularPrice"] - cabin.get("discount", 0),
#                     "image": cabin["image"],
#                     "details_url": f"http://localhost:3000/cabins/{cabin['_id']}",
#                 }
#                 for cabin in cabins
#             ]
#
#             print(f"Found {len(available_cabins)} available cabins after filtering.")
#
#             if available_cabins:
#                 # Gửi tin nhắn cho mỗi cabin riêng lẻ
#                 for cabin in available_cabins:
#                     # Tạo tin nhắn chính
#                     message = f"🏡 *{cabin['name']}*\n💰 ${cabin['price']}/night"
#                     print(
#                         f"Sending message for cabin: {cabin['name']} with price {cabin['price']}"
#                     )
#
#                     # Gửi thông tin cabin
#                     dispatcher.utter_message(
#                         text=message,
#                         image=cabin[
#                             "image"
#                         ],  # Sử dụng tham số image thay vì attachment
#                     )
#
#                     # Gửi nút "More Details" dưới dạng tin nhắn riêng
#                     dispatcher.utter_message(
#                         buttons=[
#                             {
#                                 "title": "More Details",
#                                 "payload": f"/cabin_details{{'cabin_id': '{cabin['details_url']}'}}",
#                             }
#                         ]
#                     )
#
#                 # # Gửi tin nhắn tổng kết
#                 # dispatcher.utter_message(
#                 #     text=f"I found {len(available_cabins)} cabins."
#                 # )
#                 print(f"Total cabins found: {len(available_cabins)}")
#                 return []
#             else:
#                 dispatcher.utter_message(text="No cabins found matching your criteria.")
#                 print("No cabins found matching your criteria.")
#                 return []
#
#         except requests.exceptions.RequestException as e:
#             dispatcher.utter_message(
#                 text="Sorry, I couldn't fetch cabin data. Please try again later."
#             )
#             print(f"Error fetching cabin data: {e}")
#             return []


class ActionSearchCabin(Action):
    def name(self) -> Text:
        return "action_search_cabin"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        try:
            # Fetch data from backend API
            print("Fetching cabin data from backend...")
            response = requests.get("http://localhost:5000/api/cabins")
            response.raise_for_status()  # Kiểm tra lỗi HTTP
            cabins = response.json()
            print(f"Fetched {len(cabins)} cabins from the API.")

            # Lấy giá trị các entity từ tracker
            # price = tracker.get_slot("price")
            # location = tracker.get_slot("location")
            # occupancy = tracker.get_slot("occupancy")
            entities = tracker.latest_message.get("entities", [])
            price = next(
                (entity["value"] for entity in entities if entity["entity"] == "price"),
                None,
            )
            location = next(
                (
                    entity["value"]
                    for entity in entities
                    if entity["entity"] == "location"
                ),
                None,
            )
            occupancy = next(
                (
                    entity["value"]
                    for entity in entities
                    if entity["entity"] == "occupancy"
                ),
                None,
            )
            print(price, location, occupancy)

            print(
                f"User provided entities - Price: {price}, Location: {location}, Occupancy: {occupancy}"
            )

            # Lọc dữ liệu nếu có entity
            filtered_cabins = cabins
            if price:
                filtered_cabins = [
                    cabin
                    for cabin in filtered_cabins
                    if cabin.get("regularPrice", 0) - cabin.get("discount", 0)
                    <= int(price)
                ]

            if location:
                filtered_cabins = [
                    cabin
                    for cabin in filtered_cabins
                    if location.lower() in cabin.get("description", "").lower()
                ]

            if occupancy:
                filtered_cabins = [
                    cabin
                    for cabin in filtered_cabins
                    if cabin.get("maxCapacity", 0) >= int(occupancy.split()[0])
                ]

            print(f"Found {len(filtered_cabins)} cabins after applying filters.")

            # Chuẩn bị danh sách cabin để gửi cho người dùng
            available_cabins = [
                {
                    "name": cabin["name"],
                    "price": cabin["regularPrice"] - cabin.get("discount", 0),
                    "image": cabin["image"],
                    "details_url": f"http://localhost:3000/cabins/{cabin['_id']}",
                }
                for cabin in filtered_cabins
            ]

            if available_cabins:
                for cabin in available_cabins:
                    message = f"🏡 *{cabin['name']}*\n💰 ${cabin['price']}/night"
                    print(
                        f"Sending message for cabin: {cabin['name']} with price {cabin['price']}"
                    )

                    dispatcher.utter_message(
                        text=message,
                        image=cabin["image"],
                    )

                    dispatcher.utter_message(
                        buttons=[
                            {
                                "title": "More Details",
                                "payload": f"/cabin_details{{'cabin_id': '{cabin['details_url']}'}}",
                            }
                        ]
                    )

                print(f"Total cabins sent to user: {len(available_cabins)}")
                return []
            else:
                dispatcher.utter_message(text="No cabins found matching your criteria.")
                print("No cabins found matching your criteria.")
                return []

        except requests.exceptions.RequestException as e:
            dispatcher.utter_message(
                text="Sorry, I couldn't fetch cabin data. Please try again later."
            )
            print(f"Error fetching cabin data: {e}")
            return []


class ActionSearchService(Action):
    def name(self) -> Text:
        return "action_search_service"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        try:
            # Gửi yêu cầu đến API backend
            print("Fetching service data from backend...")
            response = requests.get("http://localhost:5000/api/services")
            response.raise_for_status()  # Kiểm tra lỗi HTTP
            services = response.json()

            # Kiểm tra dữ liệu API trả về
            if not services or not isinstance(services, list):
                dispatcher.utter_message(
                    text="No valid service data received. Please try again later."
                )
                print("API returned no data or invalid format.")
                return []

            print(f"Fetched {len(services)} services from the API.")

            # Lọc và xử lý dữ liệu dịch vụ
            available_services = [
                {
                    "name": service["name"],
                    "price": service["regularPrice"] - service.get("discount", 0),
                    "description": service["description"],
                    "image": service.get(
                        "image", ""
                    ),  # Không phải dịch vụ nào cũng có ảnh
                    "details_url": f"http://localhost:3000/services/{service['_id']}",
                }
                for service in services
            ]

            print(
                f"Found {len(available_services)} available services after filtering."
            )
            # print(available_services)

            # Nếu có dịch vụ, gửi tin nhắn cho từng dịch vụ
            if available_services:
                for service in available_services:
                    # Tạo tin nhắn hiển thị thông tin dịch vụ
                    message = f"🔧 *{service['name']}*\n" f"💰 ${service['price']}\n"
                    dispatcher.utter_message(
                        text=message,
                        image=service["image"] if service["image"] else None,
                    )
                    # Gửi thông tin dịch vụ
                    dispatcher.utter_message(
                        buttons=[
                            {
                                "title": "See Details",
                                "payload": f"/service_details{{'service_id': '{service['details_url']}'}}",
                            }
                        ],
                    )

                # Log tổng số dịch vụ tìm được
                print(f"Total services found: {len(available_services)}")
            else:
                dispatcher.utter_message(
                    text="No services found matching your criteria."
                )
                print("No services found matching your criteria.")

            return []

        except requests.exceptions.RequestException as e:
            dispatcher.utter_message(
                text="Sorry, I couldn't fetch service data. Please try again later."
            )
            print(f"Error fetching service data: {e}")
            return []


class ActionEditProfile(Action):
    def name(self) -> Text:
        return "action_edit_profile"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Lấy thông tin userInfo từ metadata
        metadata = tracker.latest_message.get("metadata", {})
        print(f"Raw metadata: {metadata}")

        try:
            # Thử parse nếu metadata là chuỗi JSON
            if isinstance(metadata, str):
                user_info = json.loads(metadata)
            elif isinstance(metadata, dict):
                user_info = metadata.get("userInfo", {})
            else:
                user_info = {}
        except Exception as e:
            print(f"Error parsing metadata: {e}")
            user_info = {}

        print(f"Parsed user info: {user_info}")

        if user_info and user_info.get("active", False):
            # Người dùng đã đăng nhập
            dispatcher.utter_message(
                text=(
                    f"Welcome, {user_info.get('name', 'User')}! "
                    "You are logged in. Please click on the avatar icon to edit your profile."
                )
            )
            dispatcher.utter_message(
                buttons=[
                    {
                        "title": "Go to My Account",
                        "payload": f"/edit_profile{{'user_id': '{user_info.get('_id', '')}'}}",
                    }
                ]
            )
        else:
            # Người dùng chưa đăng nhập
            dispatcher.utter_message(
                text="You need to log in to edit your profile. Please click the button below to log in."
            )
            dispatcher.utter_message(
                buttons=[
                    {
                        "title": "Log In",
                        "payload": "http://localhost:3000/login",  # Use payload for Rasa routing
                    }
                ]
            )

        return []


class ActionViewBookingStatus(Action):
    def name(self) -> Text:
        return "action_view_booking_status"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Get metadata (userInfo) from the previous message
        metadata = tracker.latest_message.get("metadata", {})
        print(f"Raw metadata: {metadata}")

        try:
            # Attempt to parse metadata if it's a JSON string
            if isinstance(metadata, str):
                user_info = json.loads(metadata)
            elif isinstance(metadata, dict):
                user_info = metadata.get("userInfo", {})
            else:
                user_info = {}
        except Exception as e:
            print(f"Error parsing metadata: {e}")
            user_info = {}

        print(f"Parsed user info: {user_info}")

        # Check if the user is logged in and retrieve booking information
        if user_info and user_info.get("active", False):
            # User is logged in
            dispatcher.utter_message(
                text=(
                    f"Hello, {user_info.get('name', 'User')}! "
                    "You are currently logged in. You can view and manage your bookings here."
                )
            )
            dispatcher.utter_message(
                buttons=[
                    {
                        "title": "Go to My Booking",
                        "payload": f"/view_booking_status{{'booking_id': '{user_info.get('email', '')}'}}",
                    }
                ]
            )

        else:
            # User is not logged in
            dispatcher.utter_message(
                text="To view your booking status, please log in first."
            )
            dispatcher.utter_message(
                buttons=[
                    {
                        "title": "Log In",
                        "payload": "http://localhost:3000/login",  # Redirects to the login page
                    }
                ]
            )

        return []


class ActionViewReviews(Action):
    def name(self) -> Text:
        return "action_view_reviews"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        response = "You can view the reviews of the cabin on the details page of each cabin. If you'd like, you can also leave your own review on this page."
        dispatcher.utter_message(text=response)
        return []


class ActionDefaultFallback(Action):
    def name(self) -> Text:
        return "action_default_fallback"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: "Tracker",
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Message to inform the user about fallback
        dispatcher.utter_message(
            text="I'm sorry, I didn't quite understand that. Can you please rephrase your question or contact support?"
        )

        # Optional: Revert the user input so it doesn't affect the conversation
        return [UserUtteranceReverted()]
