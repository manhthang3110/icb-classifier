ICB Classifier
Xây dựng và triển khai pipeline xử lý dữ liệu với Python, áp dụng phân loại ngành ICB (Industry Classification Benchmark) và xuất báo cáo Excel tự động.
1. Yêu cầu môi trường
- Python 3.9+ (khuyên dùng 3.10 hoặc 3.11).

2. Cấu trúc thư mục
.
├── data/              # Input & output mẫu (.xlsx)
├── src/               # Code xử lý và phân loại ICB
├── requirements.txt   # Danh sách thư viện
└── README.md          # Tài liệu hướng dẫn


3. Cài thư viện
- Trong thư mục dự án, chạy: pip install -r requirements.txt

4. Chạy dự án
- Chạy file main.py: python main.py


----------------------------------------
Kết quả đầu ra: 
Phân loại ngành theo chuẩn ICB
Tôi triển khai hai phương pháp song song để so sánh:

- Phương pháp 1 – Fuzzy Matching
Kết quả: Điền được 45/55 ngành (~81.8%), trong đó 37/45 chính xác (~82.2%).
Ưu điểm: Dễ dàng phát hiện từ tương đồng, đồng âm; phù hợp với từ vựng phổ biến.
Hạn chế: Các từ khác âm tiết (ví dụ “sữa” cần ánh xạ về “Hàng tiêu dùng”) chưa đáp ứng tốt; phụ thuộc nhiều vào từ điển để mở rộng thêm.

- Phương pháp 2 – AI LLM (Large Language Model)
Kết quả: Điền được 55/55 ngành (100%), trong đó 37/55 chính xác (~67.3%).
Ưu điểm: Nhanh gọn, xử lý tốt các ngữ cảnh đa dạng.
Hạn chế: Cần cải thiện prompt hoặc huấn luyện bổ sung để bao phủ nhiều hơn số lượng ngành.
Nhận xét tổng hợp

--> Kết luận:
- Fuzzy phù hợp để bao quát nhiều trường hợp và dễ triển khai mở rộng.
- LLM cho kết quả chính xác tuyệt đối trên số ngành đã điền, nhưng hiện cần tối ưu thêm để tăng recall.
- Kết hợp hai phương pháp có thể xây dựng pipeline mạnh mẽ: Fuzzy để lọc top-k ứng viên, LLM để quyết định cuối cùng.
