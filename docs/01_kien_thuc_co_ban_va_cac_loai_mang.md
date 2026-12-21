# Kiến thức cơ bản và các loại mạng máy tính

## 1. Giới thiệu về mạng máy tính

Mạng máy tính là sự kết nối giữa hai hoặc nhiều thiết bị để chia sẻ tài nguyên và giao tiếp. Mạng cho phép người dùng chia sẻ tệp, máy in, kết nối Internet và ứng dụng giữa nhiều thiết bị.

Ba thành phần cơ bản của một mạng gồm:

- **Nút (Node):** thiết bị được kết nối vào mạng, ví dụ máy tính, máy in hoặc điện thoại.
- **Liên kết (Link):** đường kết nối giữa các thiết bị, có thể là cáp đồng, cáp quang hoặc kết nối không dây.
- **Giao thức (Protocol):** tập hợp quy tắc quy định cách các thiết bị trao đổi dữ liệu.

Mạng có thể đơn giản như hai máy tính kết nối Bluetooth hoặc phức tạp như Internet toàn cầu.

## 2. Các thuật ngữ cơ bản

- **Nút (Node):** bất kỳ thiết bị nào được kết nối với mạng.
- **Máy chủ đầu cuối (Host):** thiết bị có địa chỉ IP và có thể gửi hoặc nhận dữ liệu qua mạng.
- **Máy khách (Client):** thiết bị hoặc chương trình yêu cầu tài nguyên, dữ liệu hoặc dịch vụ từ hệ thống khác.
- **Máy chủ (Server):** hệ thống cung cấp tài nguyên hoặc dịch vụ cho máy khách, chẳng hạn web, tệp hoặc email.
- **Mạng ngang hàng (Peer-to-Peer, P2P):** mô hình trong đó các thiết bị có thể vừa cung cấp vừa sử dụng tài nguyên trực tiếp từ nhau.
- **Giao thức (Protocol):** quy tắc giao tiếp giữa các thiết bị.

### 2.1. Mô hình Client-Server

Trong mô hình client-server, máy khách gửi yêu cầu đến máy chủ và máy chủ xử lý rồi phản hồi.

**Ví dụ:** Khi người dùng truy cập một trang web, trình duyệt đóng vai trò máy khách gửi yêu cầu đến máy chủ web. Máy chủ phản hồi nội dung trang web để trình duyệt hiển thị. Máy khách và máy chủ có thể nằm ở những vị trí địa lý rất xa nhau.

### 2.2. Mô hình Peer-to-Peer

Trong mô hình P2P, các thiết bị có thể trao đổi tài nguyên trực tiếp mà không nhất thiết phải thông qua một máy chủ trung tâm. Mô hình này được sử dụng trong một số ứng dụng chia sẻ tệp và giao tiếp ngang hàng.

## 3. Các loại mạng theo phạm vi

Mạng thường được phân loại theo phạm vi địa lý và mục đích sử dụng.

### 3.1. PAN - Personal Area Network

PAN là mạng cá nhân kết nối các thiết bị ở phạm vi rất gần một người dùng, thường trong khoảng vài mét đến khoảng 10 mét.

**Ví dụ:** điện thoại kết nối tai nghe Bluetooth hoặc đồng hồ thông minh.

### 3.2. LAN - Local Area Network

LAN là mạng cục bộ kết nối các thiết bị trong một khu vực nhỏ như nhà ở, văn phòng, phòng máy hoặc trường học.

**Ví dụ:** các máy tính trong phòng thực hành kết nối với nhau qua switch.

### 3.3. CAN - Campus Area Network

CAN kết nối nhiều mạng LAN trong một khu vực giới hạn như khuôn viên trường đại học hoặc khuôn viên doanh nghiệp.

### 3.4. MAN - Metropolitan Area Network

MAN là mạng có phạm vi lớn hơn LAN, thường bao phủ một thành phố hoặc khu vực đô thị.

**Ví dụ:** hệ thống mạng kết nối các cơ sở thư viện trong cùng một thành phố.

### 3.5. WAN - Wide Area Network

WAN kết nối các mạng ở khoảng cách địa lý lớn, có thể giữa các thành phố, quốc gia hoặc châu lục. WAN thường sử dụng hạ tầng viễn thông và các đường truyền của nhà cung cấp dịch vụ.

**Ví dụ:** mạng kết nối các chi nhánh của một công ty ở nhiều tỉnh hoặc quốc gia.

### 3.6. Internet

Internet là mạng lưới toàn cầu kết nối rất nhiều mạng độc lập với nhau, sử dụng bộ giao thức TCP/IP để trao đổi dữ liệu. Internet thường được xem là ví dụ lớn nhất của mạng liên mạng toàn cầu.

## 4. So sánh các loại mạng

| Loại mạng | Phạm vi điển hình | Ví dụ |
|---|---|---|
| PAN | Quanh một cá nhân, thường vài mét | Tai nghe Bluetooth |
| LAN | Nhà, văn phòng, tòa nhà | Mạng văn phòng |
| CAN | Khuôn viên trường hoặc doanh nghiệp | Mạng toàn trường đại học |
| MAN | Thành phố hoặc khu đô thị | Mạng kết nối các cơ sở trong thành phố |
| WAN | Khu vực địa lý rộng, liên tỉnh hoặc quốc tế | Mạng doanh nghiệp nhiều chi nhánh |

Thứ tự phạm vi thường gặp từ nhỏ đến lớn là: **PAN → LAN → CAN → MAN → WAN**. Đây là cách khái quát để so sánh phạm vi; tốc độ thực tế phụ thuộc vào công nghệ, hạ tầng và cấu hình mạng, không chỉ phụ thuộc vào kích thước mạng.

## 5. Thuật ngữ và hệ thống số liên quan

- **Nhị phân (Binary):** hệ đếm cơ số 2, chỉ sử dụng hai chữ số 0 và 1.
- **Thập lục phân (Hexadecimal):** hệ đếm cơ số 16, sử dụng các ký hiệu 0–9 và A–F.
- **Địa chỉ MAC:** địa chỉ lớp liên kết dữ liệu dùng để nhận diện giao diện mạng trong mạng cục bộ. Địa chỉ MAC phổ biến có độ dài 48 bit và thường được biểu diễn bằng sáu cặp ký tự thập lục phân, ví dụ `00:1A:2B:3C:4D:5E`.
