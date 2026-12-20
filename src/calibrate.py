from rag import KnowledgeBase

# NHÓM A: câu hỏi CÓ trong giáo trình (sửa cho khớp mục lục sách của bạn)
IN_SCOPE = [
    "Giới thiệu về WAN",
    "VLAN là gì và dùng để làm gì",
    "Giao thức STP hoạt động như thế nào",
    "Cách cấu hình định tuyến tĩnh trên router",
    "Danh sách kiểm soát truy cập ACL là gì",
    "DHCP cấp địa chỉ IP như thế nào",
    "Giao thức định tuyến RIP hoạt động ra sao",
    "NAT dùng để làm gì",
    "Sự khác nhau giữa switch và router",
    "Trunking và giao thức 802.1Q",
]

# NHÓM B: câu về mạng nhưng giáo trình KHÔNG đề cập (kiểm tra bằng cách tìm từ khóa trong PDF)
OUT_OF_SCOPE = [
    "Giao thức QUIC hoạt động như thế nào",
    "Cách cấu hình WireGuard VPN trên Linux",
    "Mạng di động 5G NR hoạt động ra sao",
    "Kubernetes quản lý mạng giữa các pod thế nào",
    "Chuẩn Wi-Fi 6E khác Wi-Fi 6 chỗ nào",
    "Cách cài đặt mạng nơ-ron tích chập bằng PyTorch",
    "Cách nấu phở bò",
    "Thủ đô của nước Pháp là gì",
    "Cách tăng điểm TOEIC trong một tháng",
    "Giá vàng hôm nay bao nhiêu",
]


def top_score(kb, q):
    hits = kb.search(q, k=1, min_score=-1.0)  # -1 để không lọc gì cả
    return (hits[0][0], hits[0][1]) if hits else (0.0, "")


def main():
    kb = KnowledgeBase()
    results = {"A": [], "B": []}

    print("\n=== NHÓM A: CÓ trong giáo trình ===")
    for q in IN_SCOPE:
        s, src = top_score(kb, q)
        results["A"].append(s)
        print(f"{s:.3f}  {q}   -> {src}")

    print("\n=== NHÓM B: KHÔNG có trong giáo trình ===")
    for q in OUT_OF_SCOPE:
        s, src = top_score(kb, q)
        results["B"].append(s)
        print(f"{s:.3f}  {q}   -> {src}")

    a, b = results["A"], results["B"]
    print("\n=== TỔNG HỢP ===")
    print(f"Nhóm A (có):    min={min(a):.3f}  trung bình={sum(a)/len(a):.3f}  max={max(a):.3f}")
    print(f"Nhóm B (không): min={min(b):.3f}  trung bình={sum(b)/len(b):.3f}  max={max(b):.3f}")

    # Quét ngưỡng, chọn ngưỡng đúng nhiều nhất (hòa thì chọn ngưỡng giữa dải tốt nhất)
    candidates = sorted(set(round(x, 3) for x in a + b))
    best, best_acc = [], -1
    for t in candidates:
        correct = sum(s >= t for s in a) + sum(s < t for s in b)
        acc = correct / (len(a) + len(b))
        if acc > best_acc + 1e-9:
            best, best_acc = [t], acc
        elif abs(acc - best_acc) < 1e-9:
            best.append(t)
    chosen = sum(best) / len(best)

    print(f"\nNgưỡng đề xuất: MIN_SCORE={chosen:.2f}  (độ chính xác phân tách {best_acc:.0%})")
    if min(a) > max(b):
        print("Hai nhóm tách rời hoàn toàn: ngưỡng ở giữa khoảng "
              f"({max(b):.3f}, {min(a):.3f}) là an toàn.")
    else:
        print("CẢNH BÁO: hai nhóm điểm chồng lấn nhau. Ngưỡng đơn thuần không phân biệt hoàn hảo; "
              "bot vẫn cần dựa vào quy tắc trong prompt để từ chối các câu còn lọt qua.")


if __name__ == "__main__":
    main()