# Rasa Chatbot cho hệ thống đặt Cabin

## 1. Tổng quan

Project chatbot được xây dựng trên nền tảng Rasa nhằm hỗ trợ các tác vụ liên quan đến hệ thống đặt cabin/khách sạn. Bot tập trung vào các nhóm nghiệp vụ như tìm cabin, tra cứu dịch vụ, xem trạng thái booking, hỏi thông tin khách sạn, tiếp nhận complaint và hỗ trợ người dùng trong quá trình tương tác với hệ thống đặt phòng.

Project còn mở rộng thêm `custom actions`, `custom input channel` và một số `custom NLU components` để phục vụ mục tiêu nghiên cứu, thử nghiệm và tích hợp với backend bên ngoài.

## 2. Mục tiêu project

Project hướng tới các mục tiêu chính sau:

- Xây dựng chatbot tiếng Anh cho bài toán hỗ trợ đặt cabin/khách sạn.
- Nhận diện `intent` và `entity` từ câu hỏi người dùng.
- Điều phối hội thoại bằng `stories`, `rules` và `policies` của Rasa.
- Gọi backend API để lấy dữ liệu cabin và dịch vụ theo thời gian thực.
- Hỗ trợ tích hợp với frontend hoặc hệ thống trung gian thông qua `REST`, `Socket.IO` và `custom channel`.
- Tạo nền tảng để thử nghiệm các kỹ thuật mở rộng trong pipeline NLU.

## 3. Phạm vi chức năng hiện có

Bot hiện đang bao phủ các luồng nghiệp vụ sau:

- Chào hỏi, kết thúc hội thoại, phản hồi lời cảm ơn.
- Tìm cabin theo một số điều kiện như `price`, `location`, `occupancy`.
- Tìm dịch vụ bổ sung.
- Xem trạng thái booking.
- Xem review.
- Hỗ trợ chỉnh sửa profile.
- Cung cấp địa chỉ và thông tin liên hệ khách sạn.
- Trả lời về tiện ích, chính sách, khung giờ check-in/check-out.
- Giải thích phương thức thanh toán, ưu đãi, late check-in.
- Tiếp nhận complaint và fallback khi bot không hiểu yêu cầu.

## 4. Kiến trúc kỹ thuật

Project sử dụng kiến trúc Rasa tiêu chuẩn, mở rộng theo các lớp sau:

### 4.1. NLU layer

`config.yml` đang cấu hình pipeline hoạt động với các thành phần chính:

- `SpacyNLP` với model `en_core_web_md`
- `SpacyTokenizer`
- `SpacyFeaturizer`
- `RegexFeaturizer`
- `LexicalSyntacticFeaturizer`
- `CountVectorsFeaturizer`
- `CRFEntityExtractor`
- `SklearnIntentClassifier`
- `FallbackClassifier`

Ngoài pipeline đang dùng, thư mục `custom_components/` còn chứa các component mở rộng để thử nghiệm:

- `SpellCheckerCustomComponent`
- `ContractionExpander`
- `CustomStopWordsRemover`
- `SVMIntentClassifier`

Các component này hiện chưa được bật trong pipeline chính nhưng là phần mở rộng quan trọng của project.

### 4.2. Dialogue management layer

Project sử dụng các policy sau:

- `MemoizationPolicy`
- `TEDPolicy`
- `RulePolicy`

Luồng hội thoại được định nghĩa trong:

- `data/stories.yml`
- `data/rules.yml`
- `tests/test_stories.yml`

### 4.3. Action layer

Các `custom actions` được cài đặt trong `actions/actions.py`. Một số action tiêu biểu:

- `action_search_cabin`
- `action_search_service`
- `action_view_booking_status`
- `action_edit_profile`
- `action_provide_hotel_address`
- `action_provide_hotel_contact`
- `action_list_hotel_facilities`
- `action_explain_hotel_policy`
- `action_list_discounts`
- `action_explain_late_checkin`
- `action_handle_complaint`
- `action_default_fallback`

Một số action gọi trực tiếp backend API tại `http://localhost:5000/api/...` để lấy dữ liệu cabin và dịch vụ.

### 4.4. Channel layer

Project hỗ trợ các channel sau:

- `rest`
- `socketio`
- `addons.custom_channel.MyIO`

`MyIO` là `custom input channel` được cài đặt trong `addons/custom_channel.py`, cho phép nhận `sender`, `message`, `metadata` từ request JSON và chuyển tiếp vào Rasa.

## 5. Cấu trúc thư mục

```text
rasa_chatbot/
|-- actions/                  # Custom actions chạy qua rasa-sdk
|-- addons/                   # Custom channel và phần mở rộng tích hợp
|-- custom_components/        # Custom NLU components để thử nghiệm
|-- data/                     # NLU data, stories, rules, tài nguyên phụ trợ
|   |-- dictionaries/
|   `-- resources/
|-- models/                   # Model đã train
|-- results/                  # Kết quả evaluate/test
|-- tensorboard/              # TensorBoard logs
|-- tests/                    # Test stories
|-- config.yml                # Pipeline NLU và policies
|-- domain.yml                # Intents, entities, responses, actions
|-- credentials.yml           # Cấu hình channel kết nối
`-- endpoints.yml             # Action endpoint và các endpoint mở rộng
```

## 6. Thành phần dữ liệu

### 6.1. Domain

`domain.yml` khai báo:

- `intents`
- `entities`
- `actions`
- `responses`
- `session_config`

Các intent hiện tại tập trung vào domain đặt cabin/khách sạn và hỗ trợ khách hàng.

### 6.2. Dữ liệu huấn luyện

`data/nlu.yml` chứa:

- Dữ liệu huấn luyện cho nhiều `intent`
- `regex features`
- `synonyms`
- `lookup tables`

Ngôn ngữ cấu hình hiện tại là `en`, do đó các mẫu câu huấn luyện chủ yếu là tiếng Anh.

## 7. Phụ thuộc hệ thống

Project cần tối thiểu các thành phần sau:

- Python 3.10 hoặc phiên bản tương thích với môi trường Rasa đang sử dụng
- `rasa`
- `rasa-sdk`
- `spacy`
- SpaCy model `en_core_web_md`

Các thư viện bổ sung cho custom components đang được liệt kê trong `custom_components/requirements.txt`:

- `textblob`
- `pyenchant`
- `scikit-learn`
- `numpy`

## 8. Hướng dẫn cài đặt

### 8.1. Tạo môi trường ảo

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 8.2. Cài thư viện

```powershell
pip install rasa rasa-sdk spacy
pip install -r custom_components/requirements.txt
python -m spacy download en_core_web_md
```

Lưu ý:

- Nếu project có ràng buộc version cụ thể của `rasa` hoặc `rasa-sdk`, cần bổ sung file `requirements.txt` chuẩn hóa để đảm bảo tính reproducible.
- `pyenchant` có thể yêu cầu cài thêm dictionary backend ở hệ điều hành.

## 9. Hướng dẫn chạy project

### 9.1. Train model

```powershell
rasa train
```

### 9.2. Chạy action server

```powershell
rasa run actions
```

Action server mặc định được cấu hình tại:

```text
http://localhost:5055/webhook
```

### 9.3. Chạy chatbot

```powershell
rasa run --enable-api --cors "*"
```

Nếu cần chạy với `Socket.IO`, cấu hình đã có trong `credentials.yml`.

### 9.4. Chạy ở chế độ shell

```powershell
rasa shell
```

## 10. Kiểm thử và đánh giá

Project có sẵn dữ liệu kiểm thử hội thoại trong `tests/test_stories.yml`.

Các lệnh thường dùng:

```powershell
rasa test
rasa test nlu
rasa test core
```

Các artifact đánh giá thường được sinh ra trong:

- `results/`
- `tensorboard/`
- `.rasa/`

## 11. Tích hợp với hệ thống ngoài

Project hiện phụ thuộc vào một số endpoint cục bộ:

- Backend cabin/service: `http://localhost:5000/api/cabins`
- Backend cabin/service: `http://localhost:5000/api/services`
- Frontend cabin: `http://localhost:3000/cabins/{id}`
- Frontend service: `http://localhost:3000/services/{id}`
- Frontend login: `http://localhost:3000/login`
- Rasa API channel: `http://localhost:5002/api`

## 12. Tệp cấu hình quan trọng

- `config.yml`: cấu hình pipeline NLU và dialogue policies
- `domain.yml`: định nghĩa intent, entity, response, action
- `data/nlu.yml`: dữ liệu huấn luyện NLU
- `data/stories.yml`: kịch bản hội thoại
- `data/rules.yml`: luật điều hướng hội thoại
- `actions/actions.py`: custom actions
- `credentials.yml`: channel credentials
- `endpoints.yml`: endpoint cho action server
