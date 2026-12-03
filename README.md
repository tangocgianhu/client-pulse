# Client Pulse

**Vòng phản hồi Khách hàng → Kỹ thuật → Sản phẩm cho giải pháp AI doanh nghiệp, có lớp học tập an toàn dữ liệu cá nhân**

> Đây là **concept và prototype** do tôi tự đề xuất khi ứng tuyển vị trí *Solution Consultant / Presales*. Repo chỉ thể hiện cách tôi nhìn vấn đề và kế hoạch dự kiến triển khai sau khi được nhận. Đây **không phải** sản phẩm đã chạy thật.
> **Toàn bộ dữ liệu là giả lập.** Tên khách hàng, cá nhân, số điện thoại, CCCD, số tài khoản và email đều được sinh ngẫu nhiên.

🔗 **Demo trực tuyến:** `https://<github-username>.github.io/client-pulse/demo/` *(cập nhật sau khi bật GitHub Pages)*

---

## 1. Vấn đề: những nút thắt của Presale sau khi ký hợp đồng

Khi doanh nghiệp đã dùng Callbot, Chatbot, eKYC, OCR hay Speech-to-Text, phản hồi của khách hàng thường đến từ nhiều kênh như email, Zalo, hotline và các buổi họp. Presale thường phải đứng giữa khách hàng và đội kỹ thuật để chuyển thông tin qua lại. Từ đó phát sinh 4 nhóm vấn đề:

| Nhóm | Ví dụ | Hệ quả nếu xử lý thủ công |
|---|---|---|
| **Sự cố** | Callbot hiểu sai ý định, eKYC từ chối nhầm, gián đoạn giờ cao điểm | Chuyển qua nhiều người mới đến được kỹ thuật, khách phải nhắc lại nhiều lần |
| **Yêu cầu tính năng** | Nhận diện giọng địa phương, tích hợp CRM, đọc chip NFC | Chỉ nằm trong email riêng lẻ nên Product không thấy nhiều khách đang cần cùng một thứ |
| **Câu hỏi sử dụng** | Cách sửa kịch bản bot, hạn mức gói dịch vụ | Presale phải trả lời lặp đi lặp lại cùng một câu |
| **Lo ngại bảo mật** | Dữ liệu lưu ở đâu, có dùng để huấn luyện không, có ra nước ngoài không | Làm chậm gia hạn và mở rộng hợp đồng, nhất là với ngân hàng và khối nhà nước |

Ngoài ra, **dữ liệu phản hồi thật là nguồn quý để cải thiện mô hình**, nhưng lại chứa dữ liệu cá nhân. Từ ngày 1/1/2026, Luật Bảo vệ dữ liệu cá nhân (Luật số 91/2025/QH15) có hiệu lực, nên không thể đưa thẳng dữ liệu này vào huấn luyện.

## 2. Giải pháp đề xuất

```mermaid
flowchart LR
    A[Khách hàng<br/>Cổng phản hồi / Email / Hotline] --> B[Che dữ liệu cá nhân<br/>PII masking]
    B --> C{AI phân loại<br/>& đánh giá ưu tiên}
    C -->|Sự cố| D[Kỹ thuật vận hành]
    C -->|Yêu cầu tính năng| E[Product Owner]
    C -->|Câu hỏi sử dụng| F[Presale / Kho FAQ]
    C -->|Lo ngại bảo mật| G[Presale + Tuân thủ]
    E --> H[Gom cụm yêu cầu<br/>Báo cáo Tiếng nói thị trường]
    G --> I[Bộ tài liệu bảo mật<br/>trả lời sẵn]
    B --> J{Mức đồng ý<br/>của khách hàng}
    J -->|0 – Không dùng| K[Loại khỏi huấn luyện]
    J -->|1 – Mô hình riêng| L[Tập dữ liệu riêng của KH]
    J -->|2 – Đóng góp chung| M[Tập dữ liệu chung<br/>đã khử nhận dạng]
    B -.-> N[(Nhật ký kiểm toán)]
    J -.-> N
```

**Bốn thành phần chính**

1. **Một cổng phản hồi duy nhất.** Khách hàng viết bằng ngôn ngữ tự nhiên, không cần biết phải gửi cho ai.
2. **AI phân loại và điều phối.** Hệ thống xếp ticket vào 4 nhóm, chấm mức ưu tiên và chuyển đúng đầu mối kèm SLA.
3. **Tiếng nói thị trường.** Hệ thống gom cụm yêu cầu tính năng của nhiều khách hàng, xếp theo *số khách hàng khác nhau* cùng yêu cầu, để Product ưu tiên dựa trên dữ liệu.
4. **Privacy-Safe Learning Loop.** Dữ liệu cá nhân được che **trước** khi bất kỳ ai ở phía kỹ thuật nhìn thấy. Khách hàng tự chọn một trong 3 mức đồng ý cho việc dùng dữ liệu để huấn luyện, và mọi thao tác đều được ghi vết.

> **Lưu ý thuật ngữ:** dữ liệu *mã hóa* thì không huấn luyện được. Cách đúng là *khử nhận dạng* (che hoặc thay thế PII). Ở giai đoạn sau có thể kết hợp federated learning, differential privacy hoặc dữ liệu tổng hợp (synthetic data).

## 3. Nội dung repo

```
client-pulse/
├── README.md
├── demo/
│   ├── index.html          # Mockup tương tác, mở trực tiếp bằng trình duyệt
│   └── template.html       # Mẫu HTML trước khi nhúng dữ liệu
├── data/
│   ├── sample_tickets.csv          # 60 ticket giả lập (tháng 11/2026)
│   └── sample_tickets_masked.csv   # Cùng dữ liệu sau khi che PII
├── src/
│   ├── generate_sample_data.py     # Sinh dữ liệu giả lập (seed cố định)
│   ├── pii_masking.py              # Che PII tiếng Việt: CLI + thư viện
│   └── build_demo.py               # Nhúng dữ liệu vào demo
└── tests/
    └── test_pii_masking.py         # 12 test
```

### Demo có 4 màn hình

| Tab | Người dùng | Nội dung |
|---|---|---|
| 1. Khách hàng gửi phản hồi | Khách hàng / Presale | Nhập phản hồi, xem hệ thống phân loại, chọn đầu mối, che PII và kiểm tra mức đồng ý |
| 2. Hộp ticket cho Kỹ thuật | Kỹ thuật, Presale | Danh sách ticket đã che PII, lọc theo nhóm, đầu mối, sản phẩm. Xem bản gốc phải có quyền và hành động này bị ghi vết |
| 3. Tiếng nói thị trường | Product Owner, Ban lãnh đạo | Cụm yêu cầu tính năng, ma trận sản phẩm × nhóm, các lo ngại bảo mật thường gặp |
| 4. Dữ liệu & đồng ý huấn luyện | Tuân thủ, đội AI | Mức đồng ý của từng khách hàng, hàng đợi huấn luyện, nhật ký kiểm toán |

## 4. Cách chạy

```bash
# 1. Sinh dữ liệu giả lập
python src/generate_sample_data.py

# 2. Che PII cho toàn bộ file
python src/pii_masking.py --csv data/sample_tickets.csv --out data/sample_tickets_masked.csv

# 3. Che PII cho một câu
python src/pii_masking.py "Chị Nguyễn Thị Lan, SĐT 0912 345 678, CCCD 001203004567"
# -> Chị [TÊN], SĐT [SĐT], CCCD [CCCD]

# 4. Dựng lại demo, sau đó mở demo/index.html
python src/build_demo.py

# 5. Chạy test
pip install -r requirements-dev.txt
python -m pytest -q
```

Chỉ cần Python 3.9 trở lên, không cần thư viện ngoài. Riêng pytest dùng để chạy test.

### Kết quả chạy thử trên dữ liệu mẫu

```
Đã che PII cho 60 dòng -> data/sample_tickets_masked.csv
  TÊN            12
  SĐT            7
  EMAIL          3
  ĐỊA_CHỈ        2
  CCCD           1
  STK            1
12 passed
```

Sau khi che, kiểm tra tự động không còn dòng nào chứa chuỗi số dài, email hay họ tên đứng sau từ xưng hô. Bản JavaScript trong demo cho kết quả giống hệt bản Python trên cả 60 ticket.

### Các loại PII được che

| Nhãn | Nhận diện | Ghi chú |
|---|---|---|
| `[EMAIL]` | Địa chỉ email | |
| `[CCCD]` | Đúng 12 chữ số liền nhau | |
| `[STK]` | Số có 8–22 ký tự đứng sau “STK”, “số tài khoản” | Cần ngữ cảnh để không che nhầm số tiền |
| `[SĐT]` | Bắt đầu bằng 0 hoặc +84, theo sau 9 chữ số, chấp nhận dấu cách hoặc dấu chấm | |
| `[SỐ_ĐỊNH_DANH]` | Chuỗi 9–16 chữ số còn sót | Lưới an toàn |
| `[ĐỊA_CHỈ]` | Phần sau “địa chỉ:” hoặc “ở số …” | |
| `[TÊN]` | Từ 2 từ viết hoa trở lên, đứng sau anh, chị, ông, bà, khách hàng, họ tên, người phụ trách… | Ưu tiên độ chính xác: tên một chữ như “anh Nam” sẽ không bị che |

## 5. Kế hoạch dự kiến 30 – 60 – 90 ngày nếu được nhận

| Giai đoạn | Mục tiêu | Việc cụ thể |
|---|---|---|
| **30 ngày: Hiểu** | Nắm sản phẩm và quy trình hiện tại | Học sâu danh mục giải pháp. Tham gia các buổi làm việc với khách hàng. Gom và gắn nhãn thủ công các phản hồi gần đây theo 4 nhóm để đo xem đâu là nút thắt lớn nhất |
| **60 ngày: Thử nghiệm** | Chạy pilot với 1–2 khách hàng | Dùng form và bảng theo dõi đơn giản. Thử mô hình ngôn ngữ nội bộ để phân loại. Soạn bản đầu tiên của bộ FAQ bảo mật từ các câu hỏi thật |
| **90 ngày: Đo lường** | Đánh giá và đề xuất mở rộng | So sánh trước và sau pilot. Trình báo cáo Tiếng nói thị trường đầu tiên cho Product. Cùng bộ phận pháp chế thống nhất cơ chế đồng ý dữ liệu |

**Chỉ số dự kiến theo dõi** (chưa có số nền, sẽ đo trong 30 ngày đầu):
- Thời gian từ khi khách gửi đến khi đúng người nhận được ticket
- Tỷ lệ ticket phải chuyển lại vì gửi sai đầu mối
- Số câu hỏi sử dụng được trả lời bằng FAQ, không cần chuyển người
- Thời gian trả lời một câu hỏi bảo mật trong quá trình bán hàng
- Số yêu cầu tính năng có từ 3 khách hàng trở lên cùng cần

## 6. Bối cảnh pháp lý tham khảo

- **Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15**, hiệu lực từ 1/1/2026. Luật có quy định về khử nhận dạng dữ liệu cá nhân và về xử lý dữ liệu cá nhân trong trí tuệ nhân tạo, không được xử lý vượt quá mục đích đã thông báo.
- **Nghị định 356/2025/NĐ-CP** hướng dẫn Luật, thay thế Nghị định 13/2023/NĐ-CP.

*Đây là tóm tắt để định hướng thiết kế, không phải tư vấn pháp lý. Khi triển khai thật cần bộ phận pháp chế rà soát.*

## 7. Giới hạn của prototype

- Bước phân loại trong demo **mô phỏng bằng luật từ khóa**. Bản thật sẽ dùng mô hình ngôn ngữ tiếng Việt, kèm bộ dữ liệu gắn nhãn để đánh giá.
- Che PII bằng regex và heuristic sẽ bỏ sót tên không có từ xưng hô đứng trước, hoặc địa chỉ viết tự do. Hướng nâng cấp là kết hợp mô hình NER tiếng Việt và cho người duyệt lại mẫu ngẫu nhiên.
- Tất cả chỉ số trong demo được tính từ dữ liệu giả lập, không phản ánh bất kỳ doanh nghiệp nào.
- Repo không dùng tên, logo hay dữ liệu nội bộ của bất kỳ công ty nào.

---

**Tác giả:** Tạ Ngọc Gia Như. Business Development, học viên Thạc sĩ Khoa học Dữ liệu (ĐH Khoa học Tự nhiên, ĐHQG Hà Nội).
