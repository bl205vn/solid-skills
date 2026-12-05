# Solid Practice — hướng dẫn sử dụng

Skill nền cho cách nhận việc, thực hiện và kiểm chứng kết quả. Có thể dùng cho code, nghiên cứu, phân tích, viết nội dung, dữ liệu và tạo tài liệu/hình ảnh. Nội dung chỉ dẫn dùng tiếng Anh để thuận tiện trao đổi giữa các hệ thống; AI vẫn trả lời theo ngôn ngữ của người dùng.

## Nền tảng SOLID

Phần [hướng dẫn kỹ thuật](references/engineering.md) diễn đạt đầy đủ S–O–L–I–D theo cách giải thích của Robert C. Martin, bổ sung hợp đồng hành vi từ nghiên cứu Liskov–Wing. Nguồn chính và phạm vi diễn giải được ghi trong [SOURCES.md](SOURCES.md).

Khi làm phần mềm, AI cần giữ đúng nguyên tắc liên quan tới thay đổi đang thực hiện. Không được dùng lý do "đơn giản" hoặc "thực dụng" để bỏ qua một vi phạm đã xác định. Nếu yêu cầu, phạm vi hoặc ràng buộc hiện có gây xung đột, AI phải nêu cụ thể vấn đề và cách xử lý; không tuyên bố đã tuân thủ chỉ vì test chạy xanh.

Với tác vụ ngoài phần mềm, skill vận dụng các ý tưởng như trách nhiệm rõ ràng và cam kết đầu ra ổn định. Đây là phép vận dụng của gói skill, không phải tuyên bố của Martin hay chứng nhận mọi tác vụ đều "đạt SOLID". Không cần tạo class, interface hoặc quy trình thừa cho một yêu cầu dịch hay viết nội dung.

## Có thể dùng cho mọi AI không?

Đây là hướng dẫn Markdown không phụ thuộc một API, framework hay công cụ cụ thể. AI có khả năng đọc và làm theo hướng dẫn có thể sử dụng nó. Tuy nhiên:

- Ứng dụng phải hỗ trợ nạp skill, tệp hướng dẫn hoặc nội dung prompt.
- Skill không tự cài công cụ, tạo quyền truy cập hoặc vượt giới hạn của ứng dụng.
- Không bảo đảm mọi model hiểu và tuân thủ giống nhau; cũng không thay thế kiến thức chuyên môn.
- Với câu hỏi đơn giản, skill yêu cầu trả lời trực tiếp, không dựng quy trình phức tạp.

## Dùng như một skill

Thư mục cần đưa vào cơ chế skill của ứng dụng là **toàn bộ `solid-practice/`**, giữ nguyên `SKILL.md`, `references/engineering.md` và các tệp đi kèm. Chọn/gọi skill theo cách ứng dụng hỗ trợ. Việc lưu trong Downloads chưa có nghĩa skill đã được cài hoặc kích hoạt tự động.

## Dùng khi ứng dụng không hỗ trợ skill

Đính kèm hoặc đưa nội dung `SKILL.md` vào hướng dẫn của cuộc trò chuyện. Nếu làm về code, cung cấp thêm `references/engineering.md`; nếu ứng dụng không đọc được liên kết tương đối, cần đính kèm tệp đó riêng.

Ví dụ yêu cầu:

> Dùng Solid Practice trong tệp đính kèm cho nhiệm vụ này. Điều chỉnh mức kiểm tra theo tác vụ; trả lời trực tiếp nếu việc đơn giản. Nhiệm vụ: …

Nếu muốn áp dụng mặc định cho nhiều dự án, dùng cơ chế hướng dẫn dùng chung của ứng dụng. Riêng Codex có `AGENTS.md` cấp người dùng; việc chọn skill tự động khác với việc luôn nạp một bộ hướng dẫn. Không ghi đè hướng dẫn cá nhân đang có khi tích hợp.

## Điểm khác với bộ SOLID cứng

- Không bắt mọi việc phải dùng TDD, class, value object hay design pattern.
- Không bỏ qua S–O–L–I–D khi chúng thực sự áp dụng; chọn cách hiện thực phù hợp với ngôn ngữ và ranh giới thiết kế.
- Không đặt hạn mức 10 dòng/hàm, 50 dòng/class hoặc 600 dòng/file cho tất cả dự án.
- Vẫn tôn trọng giới hạn bắt buộc của dự án; không tự thay baseline để làm kiểm tra xanh.
- Chỉ chia nhỏ khi có ranh giới trách nhiệm hữu ích và kiểm chứng phù hợp.
- Tự giải quyết chi tiết nhỏ có thể đảo ngược; chỉ hỏi khi thông tin thiếu ảnh hưởng đáng kể.
- Phân biệt nhận xét, lập kế hoạch và yêu cầu thực hiện; không sửa file khi chỉ được hỏi đánh giá.
- Đã được yêu cầu thực hiện thì làm đến kết quả, không dừng ở lời hứa hoặc kế hoạch.

## Kiểm chứng và cải thiện

`evals/scenarios.md` cung cấp các tình huống thử bằng hành vi. Đây là bộ đề để chạy thử, không phải báo cáo khẳng định mọi AI đã vượt qua. Kiểm tra cấu trúc skill cũng không chứng minh chất lượng đầu ra trên mọi tác vụ.

Thử trên công việc nhỏ, quan sát đầu ra và các hành động thực tế trước khi dùng rộng. Chỉ bổ sung quy tắc khi có lỗi lặp lại hoặc nhu cầu cụ thể; tránh tích lũy luật tuyệt đối từ từng trường hợp riêng lẻ.

Nguồn và những điều đã điều chỉnh được ghi trong [SOURCES.md](SOURCES.md).

Gói skill tự chứa các hướng dẫn cần thiết. Kinh nghiệm từ dự án riêng tư được ghi nhận dưới dạng nguồn thực hành; người dùng không cần quyền truy cập dự án đó.
