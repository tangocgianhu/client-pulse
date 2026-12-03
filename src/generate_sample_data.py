"""
Sinh bộ ticket GIẢ LẬP cho demo Client Pulse.

Toàn bộ khách hàng, tên người, số điện thoại, CCCD, số tài khoản, email
đều là dữ liệu bịa ngẫu nhiên, không gắn với bất kỳ cá nhân/tổ chức thật nào.

Chạy:  python src/generate_sample_data.py
Kết quả: data/sample_tickets.csv
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 2026
N_TICKETS = 60
OUT = Path(__file__).resolve().parent.parent / "data" / "sample_tickets.csv"

# Khách hàng giả lập: (tên, ngành, giá trị hợp đồng (tier), mức đồng ý dữ liệu)
# consent: 0 = Không dùng để huấn luyện
#          1 = Chỉ cải thiện mô hình riêng của khách hàng
#          2 = Đồng ý đóng góp (đã khử nhận dạng) vào mô hình chung
CLIENTS = [
    ("Ngân hàng Hướng Dương", "Tài chính - Ngân hàng", "A", 1),
    ("Ngân hàng Bình Minh", "Tài chính - Ngân hàng", "A", 0),
    ("Công ty Tài chính Sông Hồng", "Tài chính - Ngân hàng", "B", 2),
    ("Sàn TMĐT Chợ Mây", "Thương mại điện tử", "B", 2),
    ("Chuỗi bán lẻ Lá Xanh", "Bán lẻ", "C", 1),
    ("Cổng DVC tỉnh An Hòa (giả lập)", "Chính phủ / Smart City", "A", 0),
    ("Logistics Tốc Hành", "Logistics / Vận tải", "C", 2),
]

PRODUCTS = ["Callbot", "Chatbot", "eKYC", "OCR", "Speech-to-Text"]
CHANNELS = ["Cổng khách hàng", "Email", "Hotline", "Họp định kỳ"]

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Quốc", "Ngọc", "Hữu", "Thanh"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Khánh", "Linh", "Nam", "Phương", "Quân", "Trang"]
XUNG_HO = ["anh", "chị", "ông", "bà"]
DUONG = ["Trần Duy Hưng", "Láng Hạ", "Nguyễn Trãi", "Cầu Giấy", "Lê Văn Lương"]


def fake_name(rng):
    return f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"


def fake_phone(rng):
    p = "09" + "".join(str(rng.randint(0, 9)) for _ in range(8))
    style = rng.choice(["plain", "dot", "space"])
    if style == "dot":
        return f"{p[:4]}.{p[4:7]}.{p[7:]}"
    if style == "space":
        return f"{p[:4]} {p[4:7]} {p[7:]}"
    return p


def fake_cccd(rng):
    return "0" + "".join(str(rng.randint(0, 9)) for _ in range(11))


def fake_stk(rng):
    return "".join(str(rng.randint(0, 9)) for _ in range(rng.choice([10, 12, 13])))


def fake_email(name, rng):
    last = name.split()[-1].lower()
    mapping = str.maketrans("àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ",
                            "aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiiiooooooooooooooooouuuuuuuuuuuyyyyyd")
    return f"{last.translate(mapping)}{rng.randint(10, 99)}@example.com"


def fake_address(rng):
    return f"số {rng.randint(1, 200)} {rng.choice(DUONG)}, Hà Nội"


# ---- Mẫu ticket theo nhóm -------------------------------------------------
# Mỗi mẫu: (text_template, priority, cluster)  - cluster dùng cho "Tiếng nói thị trường"
INCIDENT = [
    ("Callbot hôm nay trả lời sai nhiều quá, khách {xh} {name} (SĐT {phone}) gọi tra cứu số dư mà bot báo không hiểu. Cần xử lý khẩn.", "Cao", "Callbot hiểu sai ý định"),
    ("Hệ thống eKYC báo lỗi khi khách {xh} {name} chụp CCCD {cccd}, ảnh rõ nhưng vẫn bị từ chối liên tục.", "Cao", "eKYC từ chối nhầm"),
    ("Từ 9h sáng toàn bộ cuộc gọi Callbot bị ngắt sau 30 giây, không gọi được cho khách. Đầu mối bên tôi: {name}, {email}.", "Cao", "Callbot gián đoạn"),
    ("OCR đọc sai số tiền trên hóa đơn, ví dụ hóa đơn của khách {xh} {name}, STK {stk} bị nhận thành số khác.", "Trung bình", "OCR sai trường số"),
    ("Chatbot phản hồi chậm vào giờ cao điểm 20h-22h, có lúc mất hơn 15 giây mới trả lời.", "Trung bình", "Độ trễ giờ cao điểm"),
    ("Speech-to-Text chuyển sai nhiều từ khi khách nói giọng miền Trung, khách {xh} {name} ở {address} phản ánh.", "Trung bình", "Nhận diện giọng địa phương"),
]

FEATURE = [
    ("Chúng tôi muốn Callbot nhận diện tốt hơn giọng miền Trung và miền Nam, nhiều khách ở Huế, Đà Nẵng bị bot hỏi lại.", "Trung bình", "Nhận diện giọng địa phương"),
    ("Đề xuất bổ sung tích hợp trực tiếp với CRM nội bộ để ticket Callbot tự tạo hồ sơ khách hàng.", "Trung bình", "Tích hợp CRM"),
    ("Có thể thêm chức năng xuất báo cáo Excel theo ngày cho số cuộc gọi bot xử lý thành công không?", "Thấp", "Báo cáo / xuất Excel"),
    ("Muốn eKYC hỗ trợ đọc chip NFC trên CCCD gắn chip để giảm gian lận.", "Trung bình", "eKYC đọc chip NFC"),
    ("Đề xuất OCR đọc được hóa đơn viết tay của các đại lý nhỏ.", "Thấp", "OCR chữ viết tay"),
    ("Chatbot cần trả lời song ngữ Việt - Anh cho khách nước ngoài.", "Thấp", "Song ngữ Việt - Anh"),
    ("Mong muốn có dashboard theo dõi tỷ lệ chuyển cuộc gọi từ bot sang tổng đài viên.", "Trung bình", "Báo cáo / xuất Excel"),
]

QUESTION = [
    ("Cho hỏi cách cập nhật kịch bản Callbot cho chương trình khuyến mãi tháng 12? Người phụ trách: {xh} {name}, {phone}.", "Thấp", "Hướng dẫn cấu hình kịch bản"),
    ("Làm sao để thêm câu hỏi thường gặp mới vào Chatbot mà không cần nhờ đội kỹ thuật?", "Thấp", "Hướng dẫn cấu hình kịch bản"),
    ("Gói eKYC hiện tại giới hạn bao nhiêu lượt xác thực mỗi tháng? Vượt thì tính phí thế nào?", "Thấp", "Câu hỏi gói dịch vụ"),
    ("Đội vận hành mới vào cần tài liệu hướng dẫn sử dụng trang quản trị OCR, gửi giúp qua {email}.", "Thấp", "Tài liệu hướng dẫn"),
]

SECURITY = [
    ("Ghi âm cuộc gọi của khách được lưu ở đâu, bao lâu thì xóa? Khối pháp chế yêu cầu trả lời trước khi gia hạn hợp đồng.", "Cao", "Lưu trữ & thời hạn xóa dữ liệu"),
    ("Dữ liệu CCCD khách hàng có bị chuyển ra máy chủ nước ngoài không? Chúng tôi cần cam kết bằng văn bản.", "Cao", "Dữ liệu xuyên biên giới"),
    ("Nhà cung cấp có dùng dữ liệu hội thoại của khách hàng chúng tôi để huấn luyện mô hình chung không?", "Cao", "Dùng dữ liệu để huấn luyện"),
    ("Cần bộ tài liệu đánh giá tác động xử lý dữ liệu cá nhân theo Luật BVDLCN 2025 để trình ban kiểm soát.", "Cao", "Hồ sơ tuân thủ BVDLCN"),
    ("Nhân viên nhà cung cấp nào được quyền xem log hội thoại? Có ghi vết truy cập không?", "Trung bình", "Phân quyền & nhật ký truy cập"),
]

CATEGORIES = [
    ("Sự cố", INCIDENT, 0.32),
    ("Yêu cầu tính năng", FEATURE, 0.30),
    ("Câu hỏi sử dụng", QUESTION, 0.18),
    ("Lo ngại bảo mật", SECURITY, 0.20),
]

ROUTING = {
    "Sự cố": "Kỹ thuật vận hành",
    "Yêu cầu tính năng": "Product Owner",
    "Câu hỏi sử dụng": "Presale / Kho FAQ",
    "Lo ngại bảo mật": "Presale + Đầu mối tuân thủ",
}

PRODUCT_HINT = {
    "Callbot": "Callbot", "Chatbot": "Chatbot", "eKYC": "eKYC",
    "OCR": "OCR", "Speech-to-Text": "Speech-to-Text",
}


def guess_product(text, rng):
    for key, prod in PRODUCT_HINT.items():
        if key.lower() in text.lower():
            return prod
    return rng.choice(PRODUCTS)


def main():
    rng = random.Random(SEED)
    start = datetime(2026, 11, 1, 8, 0)
    status_pool = ["Mới", "Đang xử lý", "Đã xử lý", "Đã xử lý"]
    rows = []
    for i in range(1, N_TICKETS + 1):
        cat, templates, _ = rng.choices(CATEGORIES, weights=[c[2] for c in CATEGORIES])[0]
        tmpl, priority, cluster = rng.choice(templates)
        client, industry, tier, consent = rng.choice(CLIENTS)
        name = fake_name(rng)
        text = tmpl.format(
            xh=rng.choice(XUNG_HO), name=name, phone=fake_phone(rng), cccd=fake_cccd(rng),
            stk=fake_stk(rng), email=fake_email(name, rng), address=fake_address(rng),
        )
        created = start + timedelta(days=rng.randint(0, 29), hours=rng.randint(0, 10), minutes=rng.randint(0, 59))
        rows.append({
            "ticket_id": f"CP-{i:04d}",
            "created_at": created.strftime("%Y-%m-%d %H:%M"),
            "client": client,
            "industry": industry,
            "contract_tier": tier,
            "consent_level": consent,
            "product": guess_product(text, rng),
            "channel": rng.choice(CHANNELS),
            "raw_text": text,
            "category": cat,
            "priority": priority,
            "cluster": cluster,
            "routed_to": ROUTING[cat],
            "status": rng.choice(status_pool),
        })
    rows.sort(key=lambda r: r["created_at"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Đã tạo {len(rows)} ticket giả lập -> {OUT}")


if __name__ == "__main__":
    main()
