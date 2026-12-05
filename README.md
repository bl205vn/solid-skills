# Solid Skills

Repo này gồm hai skill độc lập cho AI agent. Chọn thư mục theo việc bạn muốn làm.

| Skill | Khi nào dùng |
| --- | --- |
| [solid](solid/SKILL.md) | Viết code, sửa lỗi, refactor hoặc review thiết kế. Có tài liệu về SOLID, TDD và script đo số dòng theo tệp. |
| [solid-practice](solid-practice/README.md) | Làm việc theo phạm vi và kiểm chứng kết quả khi lập trình, nghiên cứu, phân tích hoặc viết tài liệu. |

## Cách dùng

Nếu ứng dụng hỗ trợ skill, chép nguyên thư mục `solid/` hoặc `solid-practice/` vào vị trí ứng dụng dùng để nạp skill. Giữ `SKILL.md` cùng các thư mục đi kèm để agent mở được tài liệu tham chiếu. Nếu dùng qua chat, gửi `SKILL.md` của bộ đã chọn và đính kèm tài liệu liên quan khi cần.

## Ví dụ

- Với **solid** — “Rà lại hàm này xem luồng xử lý có dễ đọc không. Chỉ đề xuất tách hàm nếu việc đó giúp người bảo trì hiểu code dễ hơn.”
- Với **solid-practice** — “So sánh hai phương án từ tài liệu đã gửi. Nêu bằng chứng cho từng nhận xét và ghi rõ điều gì còn chưa kiểm chứng.”
