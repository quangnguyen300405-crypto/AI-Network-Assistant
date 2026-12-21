# Mô hình OSI, đóng gói dữ liệu và PDU

## 1. Giới thiệu mô hình OSI

**Mô hình OSI (Open Systems Interconnection)** là mô hình tham chiếu mô tả quá trình giao tiếp mạng thành bảy lớp. Mô hình được ISO phát triển nhằm tạo ra một khuôn khổ chung để mô tả chức năng mạng, hỗ trợ khả năng tương tác giữa các hệ thống và giúp phân tích sự cố theo từng lớp.

OSI là mô hình khái niệm, không phải một giao thức hay một triển khai mạng cụ thể. Mỗi lớp đảm nhiệm một nhóm chức năng và phối hợp với các lớp liền kề.

## 2. Bảy lớp OSI

Thứ tự từ dưới lên trên:

1. **Layer 1 - Physical (Vật lý)**
2. **Layer 2 - Data Link (Liên kết dữ liệu)**
3. **Layer 3 - Network (Mạng)**
4. **Layer 4 - Transport (Vận chuyển)**
5. **Layer 5 - Session (Phiên)**
6. **Layer 6 - Presentation (Trình bày)**
7. **Layer 7 - Application (Ứng dụng)**

## 3. OSI trong khắc phục sự cố

Mô hình OSI giúp kỹ thuật viên chia nhỏ quá trình chẩn đoán thay vì kiểm tra ngẫu nhiên.

Ví dụ: máy tính đã có kết nối vật lý đến switch nhưng không nhận được địa chỉ IP hợp lệ. Có thể kiểm tra theo hướng:

- Layer 1: kiểm tra cáp, đầu nối, đèn tín hiệu và trạng thái liên kết.
- Layer 2: kiểm tra card mạng, VLAN và khả năng chuyển tiếp frame trong mạng cục bộ.
- Layer 3: kiểm tra cấu hình IP, subnet mask, default gateway và quá trình cấp phát DHCP.

Nếu liên kết vật lý hoạt động nhưng máy tính không nhận được cấu hình IP, cần xem xét các vấn đề ở lớp mạng và dịch vụ liên quan như DHCP. Đây là ví dụ về cách dùng mô hình OSI để khoanh vùng nguyên nhân; không nên kết luận nguyên nhân duy nhất khi chưa kiểm tra.

## 4. Đóng gói và giải đóng gói dữ liệu

**Đóng gói (Encapsulation)** là quá trình mỗi lớp bổ sung thông tin điều khiển, thường là header và trong một số trường hợp có trailer, vào dữ liệu nhận từ lớp phía trên khi dữ liệu đi từ ứng dụng xuống môi trường truyền.

**Giải đóng gói (Decapsulation)** là quá trình thiết bị nhận xử lý và loại bỏ các thông tin điều khiển tương ứng khi dữ liệu đi từ lớp thấp lên lớp cao.

Mỗi lớp xử lý dữ liệu theo một dạng đơn vị riêng gọi là **PDU (Protocol Data Unit - Đơn vị dữ liệu giao thức)**.

## 5. PDU theo lớp OSI

Các tên PDU thường dùng:

| Lớp OSI | Tên PDU thường dùng |
|---|---|
| Layer 1 - Physical | Bit |
| Layer 2 - Data Link | Frame (Khung) |
| Layer 3 - Network | Packet (Gói tin) |
| Layer 4 - Transport | Segment (TCP) hoặc Datagram (UDP) |
| Layer 5–7 | Data (Dữ liệu) |

Tên gọi PDU ở lớp vận chuyển phụ thuộc giao thức: TCP thường dùng segment, còn UDP thường dùng datagram.

## 6. Layer 1 - Physical (Lớp vật lý)

Lớp vật lý chịu trách nhiệm truyền các bit 0 và 1 qua môi trường vật lý. Lớp này định nghĩa những đặc tính như tín hiệu điện, tín hiệu quang, sóng vô tuyến, đầu nối, tốc độ truyền và đặc điểm môi trường truyền.

Lớp vật lý không xử lý ý nghĩa nội dung dữ liệu; nhiệm vụ chính là truyền các bit.

**PDU:** Bit.

### Thành phần và thiết bị liên quan

- Cáp đồng và cáp quang.
- Đầu nối mạng, ví dụ RJ-45.
- Hub và repeater.
- Các thành phần vật lý của card giao diện mạng (NIC).
- Anten và bộ thu phát tín hiệu không dây.

### Ví dụ kiểm tra Layer 1

Khi máy tính không có kết nối mạng, có thể kiểm tra:

1. Cáp mạng đã cắm chắc vào máy tính và switch chưa.
2. Đèn tín hiệu trên cổng mạng có sáng hoặc nhấp nháy không.
3. Thử dây cáp hoặc cổng switch khác nếu có.
4. Kiểm tra nguồn điện và trạng thái hoạt động của thiết bị mạng.

## 7. Layer 2 - Data Link (Lớp liên kết dữ liệu)

Lớp liên kết dữ liệu tổ chức các bit thành **frame** và hỗ trợ truyền dữ liệu giữa các thiết bị trong cùng một liên kết hoặc phân đoạn mạng. Lớp này sử dụng địa chỉ MAC trong nhiều công nghệ LAN để nhận diện giao diện mạng.

Một số chức năng quan trọng:

- Đóng gói dữ liệu thành frame.
- Sử dụng địa chỉ MAC để chuyển tiếp frame trong mạng LAN Ethernet.
- Phát hiện lỗi truyền frame bằng cơ chế kiểm tra như FCS (Frame Check Sequence).
- Kiểm soát truy cập môi trường truyền tùy công nghệ liên kết.

Ethernet thường được mô tả với hai phần chức năng con:

- **LLC (Logical Link Control):** cung cấp giao diện logic cho các chức năng lớp liên kết.
- **MAC (Media Access Control):** liên quan đến địa chỉ MAC và phương thức truy cập môi trường truyền.

**PDU:** Frame.

### Địa chỉ MAC

Địa chỉ MAC Ethernet phổ biến có độ dài 48 bit và thường được viết thành sáu cặp ký tự thập lục phân.

Ví dụ:

`00:1A:2B:3C:4D:5E`

Trong địa chỉ MAC unicast toàn cục được gán theo quy tắc thông thường, phần đầu có thể xác định nhà sản xuất thông qua OUI (Organizationally Unique Identifier); phần còn lại được nhà sản xuất quản lý để định danh giao diện. Không phải mọi địa chỉ MAC đều là địa chỉ unicast toàn cục được gán theo cách này, vì có địa chỉ cục bộ và địa chỉ multicast.

### Thiết bị thường liên quan đến Layer 2

- **Switch:** chuyển tiếp frame dựa trên bảng địa chỉ MAC.
- **Bridge:** kết nối và lọc lưu lượng giữa các phân đoạn mạng ở lớp liên kết dữ liệu.
- **Wireless Access Point:** cầu nối các thiết bị Wi-Fi vào mạng LAN; hoạt động liên quan đến lớp liên kết dữ liệu.
- **Network Interface Card (NIC):** giao diện mạng của thiết bị, có chức năng ở cả lớp vật lý và lớp liên kết dữ liệu tùy cách phân tích.

## 8. Quan hệ giữa Layer 1 và Layer 2

Layer 1 truyền các bit qua môi trường vật lý. Layer 2 tổ chức các bit thành frame, sử dụng thông tin liên kết như địa chỉ MAC và hỗ trợ phát hiện lỗi frame.

Ví dụ: cáp và tín hiệu có thể hoạt động bình thường ở Layer 1, nhưng máy tính vẫn có thể gặp vấn đề ở Layer 2 như cấu hình VLAN không đúng hoặc lỗi giao tiếp liên kết dữ liệu.

## 9. Câu hỏi ôn tập

1. Mô hình OSI có bao nhiêu lớp? Hãy kể tên theo thứ tự từ dưới lên.
2. OSI là mô hình tham chiếu hay một giao thức cụ thể?
3. Encapsulation và Decapsulation khác nhau như thế nào?
4. PDU ở Layer 1, Layer 2 và Layer 3 lần lượt là gì?
5. Layer 1 chịu trách nhiệm chính về điều gì?
6. Layer 2 sử dụng địa chỉ nào để nhận diện giao diện trong mạng Ethernet?
7. Switch thường được xếp vào lớp nào khi xét chức năng chuyển tiếp frame?
8. Nếu đèn link trên cổng mạng không sáng, nên bắt đầu kiểm tra ở lớp nào?
