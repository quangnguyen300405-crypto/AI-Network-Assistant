# Cấu trúc liên kết mạng (Network Topology)

## 1. Khái niệm cấu trúc liên kết mạng

**Cấu trúc liên kết mạng (Network Topology)** mô tả cách các nút và liên kết được sắp xếp trong một mạng. Cấu trúc mạng ảnh hưởng đến hiệu suất, chi phí, khả năng mở rộng, độ tin cậy và cách khắc phục sự cố.

Có hai khía cạnh chính:

- **Cấu trúc vật lý (Physical Topology):** cách bố trí thực tế của thiết bị, dây cáp và các thành phần phần cứng.
- **Cấu trúc logic (Logical Topology):** cách dữ liệu di chuyển giữa các thiết bị, không nhất thiết trùng với cách bố trí vật lý.

Một mạng có thể được kết nối vật lý theo hình sao nhưng cách dữ liệu được truyền ở tầng logic có thể có đặc điểm khác. Vì vậy, cần phân biệt hai khái niệm này khi thiết kế và xử lý sự cố.

## 2. Cấu trúc hình sao (Star Topology)

Trong cấu trúc hình sao, tất cả các nút kết nối đến một thiết bị trung tâm, thường là switch hoặc hub.

### Ưu điểm

- Dễ cài đặt, quản lý và khắc phục sự cố.
- Có thể thêm hoặc gỡ một thiết bị mà ít ảnh hưởng đến các thiết bị còn lại.
- Nếu một dây cáp hoặc một nút đầu cuối bị lỗi, thông thường chỉ thiết bị đó bị ảnh hưởng.
- Dễ xác định nhánh kết nối gặp sự cố.

### Nhược điểm

- Thiết bị trung tâm là điểm lỗi đơn (single point of failure).
- Nếu switch hoặc thiết bị trung tâm bị hỏng, nhiều hoặc toàn bộ thiết bị trong mạng có thể mất kết nối.
- Cần dây cáp riêng từ mỗi thiết bị đến thiết bị trung tâm.

Star topology là cấu trúc phổ biến trong mạng LAN hiện đại vì dễ triển khai và quản lý.

## 3. Cấu trúc lưới (Mesh Topology)

Trong cấu trúc lưới, các nút được kết nối với nhau bằng nhiều đường liên kết dự phòng.

- **Lưới đầy đủ (Full Mesh):** mỗi nút được kết nối trực tiếp với tất cả các nút còn lại.
- **Lưới một phần (Partial Mesh):** chỉ một số nút có nhiều kết nối trực tiếp; các nút khác có thể phụ thuộc vào những nút trung gian.

Cấu trúc lưới có khả năng chịu lỗi cao vì dữ liệu có thể đi theo đường thay thế khi một liên kết bị hỏng. Đổi lại, cấu trúc này có thể tốn nhiều cáp, cổng kết nối, chi phí và công sức quản trị.

### Công thức số liên kết trong mạng lưới đầy đủ

Với `n` nút, số liên kết cần thiết trong full mesh là:

`n × (n - 1) / 2`

Ví dụ với 5 nút:

`5 × (5 - 1) / 2 = 10 liên kết`

Với 10 nút:

`10 × 9 / 2 = 45 liên kết`

Số liên kết tăng nhanh khi số nút tăng, vì vậy full mesh thường không thực tế cho mạng có nhiều thiết bị đầu cuối.

## 4. Cấu trúc bus (Bus Topology)

Trong cấu trúc bus, tất cả các nút kết nối vào một đường truyền cáp chính, thường được gọi là backbone.

- Tín hiệu được truyền dọc theo đường cáp chính.
- Các nút trên đường truyền có thể nhận tín hiệu.
- Sự cố hoặc đứt cáp chính có thể làm gián đoạn toàn bộ mạng.
- Việc xác định vị trí lỗi có thể khó khăn khi mạng mở rộng.

Bus topology là cấu trúc truyền thống và ít phổ biến trong mạng LAN hiện đại.

## 5. Cấu trúc vòng (Ring Topology)

Trong cấu trúc vòng, mỗi nút kết nối với hai nút lân cận, tạo thành một vòng khép kín.

- Dữ liệu có thể di chuyển theo một chiều trong vòng đơn.
- Một số thiết kế sử dụng vòng kép để tăng khả năng dự phòng.
- Trong vòng đơn, sự cố tại một nút hoặc liên kết có thể làm gián đoạn hoạt động của vòng, tùy cơ chế bảo vệ được triển khai.

Ring topology hiện ít phổ biến hơn trong mạng LAN thông thường, nhưng vẫn có thể gặp trong một số hệ thống chuyên dụng hoặc hạ tầng cũ.

## 6. So sánh các cấu trúc liên kết

| Cấu trúc | Đặc điểm | Ưu điểm | Hạn chế |
|---|---|---|---|
| Star | Các nút kết nối đến thiết bị trung tâm | Dễ quản lý, dễ mở rộng, dễ khoanh vùng lỗi | Thiết bị trung tâm có thể là điểm lỗi đơn |
| Full Mesh | Mỗi nút kết nối trực tiếp với mọi nút khác | Dự phòng và khả năng chịu lỗi cao | Tốn nhiều liên kết và chi phí |
| Partial Mesh | Một số nút có nhiều đường kết nối | Cân bằng dự phòng và chi phí | Thiết kế, quản trị phức tạp hơn star |
| Bus | Các nút dùng chung đường cáp chính | Cấu trúc đơn giản | Lỗi backbone có thể ảnh hưởng toàn mạng |
| Ring | Các nút tạo thành vòng | Đường truyền có cấu trúc rõ ràng | Lỗi nút/liên kết có thể ảnh hưởng vòng đơn |

## 7. Tình huống thiết kế mạng văn phòng nhỏ

Một văn phòng có 5 máy tính cần kết nối mạng.

- Phương án full mesh: mỗi máy tính kết nối trực tiếp với 4 máy còn lại. Tổng số liên kết là `5 × 4 / 2 = 10`.
- Phương án star: mỗi máy tính kết nối bằng một dây riêng đến switch trung tâm. Cần 5 dây kết nối từ máy tính đến switch.

Với văn phòng nhỏ, star topology thường thực tế hơn vì ít dây hơn, dễ quản lý, dễ thêm thiết bị và chi phí thấp hơn. Full mesh có thể phù hợp hơn trong những trường hợp cần nhiều đường dự phòng giữa các nút quan trọng.

## 8. Câu hỏi ôn tập

1. Network topology là gì?
2. Physical topology khác Logical topology như thế nào?
3. Trong star topology, điều gì xảy ra nếu một máy tính bị đứt dây cáp?
4. Vì sao switch trung tâm được xem là điểm lỗi đơn trong star topology?
5. Phân biệt full mesh và partial mesh.
6. Một full mesh có 6 nút cần bao nhiêu liên kết?
7. Vì sao star topology thường phù hợp với mạng văn phòng nhỏ hơn full mesh?
