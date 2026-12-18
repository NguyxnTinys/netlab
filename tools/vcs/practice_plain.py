"""Đoạn mở đầu "Nói nôm na" cho từng bài học: so sánh đời thường + một ví dụ thực tế nhỏ.

Khóa: (module id, chỉ số bài học). Viết theo văn nói, ngắn, không thuật ngữ thừa.
"""

PLAIN = {
    # ================================================================ Chặng 1
    ('c1-osi', 0): """Hãy nghĩ tới việc gửi một món quà qua bưu điện. Bạn viết thiệp (**dữ liệu**), cho vào hộp và ghi "giao cho phòng 443" (**TCP – port**). Hộp được bỏ vào thùng ghi địa chỉ nhà người nhận (**IP**). Mỗi chặng xe tải lại dán một phiếu "từ kho này tới kho kia" (**MAC**). Người trên đường chỉ đọc đúng lớp nhãn mà họ cần.
Mỗi lần bạn mở một trang web, máy tính làm đúng việc "đóng hộp, dán nhãn" này hàng nghìn lần mỗi giây.""",
    ('c1-osi', 1): """Thử nghĩ tới một kiện hàng gửi liên tỉnh. Địa chỉ người nhận cuối cùng ghi trên kiện (**IP**) **không bao giờ đổi**. Nhưng mỗi chặng do một xe khác chở, nên phiếu "giao từ kho A tới kho B" (**MAC**) được viết lại. Router chính là các kho trung chuyển.
Vì vậy khi bắt gói trong mạng công ty, bạn không bao giờ thấy MAC của máy chủ Google: bạn chỉ thấy MAC của cái router gần nhất.""",
    ('c1-osi', 2): """Xe container chỉ chở được thùng cao tối đa 1500 (**MTU**). Thùng to hơn thì có hai cách: trạm tách nó ra (**phân mảnh**), hoặc báo người gửi đóng thùng nhỏ lại (**PMTUD**). Nếu ai đó chặn mất lời báo "thùng quá khổ" thì người gửi cứ gửi thùng to mãi, còn hàng thì không bao giờ tới.
Chuyện rất hay gặp: vào VPN công ty, đọc email bình thường, nhưng tải file đính kèm thì treo mãi. Thủ phạm thường là MTU.""",
    ('c1-l2', 0): """Hãy tưởng tượng một lễ tân mới vào làm. Lúc đầu chưa biết ai ngồi phòng nào, có thư đến là phải **gọi loa cả tòa nhà** (flood). Mỗi khi có người gửi thư đi, lễ tân ghi lại "anh A ngồi phòng 5" (**học MAC nguồn**). Lần sau có thư cho anh A thì mang thẳng tới phòng 5.
Giờ thì kẻ gian khai cả nghìn cái tên giả cho tới khi sổ ghi chép đầy. Lễ tân lại phải gọi loa cho mọi lá thư, và kẻ gian ngồi nghe được hết: đó chính là MAC flooding.""",
    ('c1-l2', 1): """ARP giống như đứng giữa phòng hỏi to "Ai là anh Hùng?" rồi tin ngay người đứng lên nhận. Kẻ gian chỉ cần cứ đứng lên nói "Tôi là Hùng" là xong: mọi thứ định đưa cho Hùng (gateway) sẽ qua tay hắn trước.
DAI giống một bảo vệ cầm danh sách nhân viên (bảng DHCP snooping) để kiểm tra xem ai có đúng là người mình nhận hay không. Wi‑Fi quán cà phê là nơi kiểu tấn công này dễ xảy ra nhất.""",
    ('c1-l2', 2): """Thử nghĩ tới một tòa nhà cho nhiều công ty thuê, mỗi công ty một tầng. Mọi tầng dùng chung hệ thống dây, nhưng loa thông báo của công ty này không vang sang tầng công ty khác (**mỗi VLAN là một broadcast domain riêng**). Đường trunk giống cái thang máy chở người của mọi công ty, và ai đi thang máy cũng phải đeo thẻ tên công ty (**tag 802.1Q**).
Ngoài thực tế, camera, Wi‑Fi khách và phòng kế toán thường được tách thành các VLAN riêng. Nhờ vậy, camera có bị hack thì cũng không "nhìn" thấy máy kế toán.""",
    ('c1-l2', 3): """Mạng có đường dự phòng giống một vòng xuyến không có đèn. Một thông báo broadcast cứ chạy vòng quanh mãi, càng chạy càng nhân lên, cho tới khi cả mạng sập (**broadcast storm**). STP tạm **rào một đoạn đường** lại cho khỏi thành vòng; khi đường chính đứt thì nó mở rào ra.
Chuyện có thật: ai đó cắm nhầm một sợi cáp nối hai ổ mạng trên tường với nhau. Nếu không có STP hoặc BPDU guard, chừng đó đủ làm sập cả tầng.""",
    ('c1-ip', 0): """Địa chỉ IP giống "tên phố + số nhà", còn subnet mask cho biết bao nhiêu chữ số đầu là tên phố. **Block size** chính là "mỗi phố có bao nhiêu nhà".
Ví dụ với /27: mỗi phố có 32 nhà, nên các phố bắt đầu ở 0, 32, 64, 96… Nhà số 77 vì vậy nằm trên phố bắt đầu từ 64. Cách này tính nhẩm trong 5 giây, khỏi phải đổi ra nhị phân.""",
    ('c1-ip', 1): """VLSM giống chia đất cho các hộ: hộ đông người lấy mảnh to trước, hộ ít người lấy mảnh nhỏ, không để phí đất. Gộp route (summarization) giống chỉ đường kiểu "mọi nhà ở quận 3 thì đi hướng này", thay vì đọc tên từng con phố.
Ví dụ thực tế: chi nhánh có 100 nhân viên, phòng server có 20 máy, còn đường nối giữa hai router chỉ cần đúng 2 địa chỉ. Chia đều cho tất cả là lãng phí.""",
    ('c1-ip', 2): """Wildcard mask là một "mặt nạ ngược": bit 0 nghĩa là **phải khớp**, bit 1 nghĩa là **sao cũng được**. Nó giống như nói "mọi số nhà từ 16 đến 23 trên phố này". IPv6 thì nhiều địa chỉ tới mức hạt cát nào cũng có thể có một cái riêng, nên không còn NAT để "trốn phía sau": firewall phải làm việc thật sự.
Chuyện hay gặp: mạng chặn IPv4 rất kỹ, nhưng quên mất IPv6 vẫn đang bật sẵn trên mọi laptop.""",
    ('c1-route', 0): """Giả sử bạn hỏi đường tới "số 5, ngõ 12, phố Huế". Một người bảo "cứ đi phố Huế", người khác bảo "vào ngõ 12 phố Huế". Cả hai đều đúng, nhưng chỉ dẫn **cụ thể hơn** sẽ thắng (longest prefix match). Nếu hai người chỉ cụ thể như nhau thì bạn tin người **đáng tin hơn** (AD), rồi mới chọn **đường ngắn hơn** (metric).
Kẻ tấn công cũng lợi dụng đúng điểm này: hắn quảng bá một route /24 cụ thể hơn để kéo traffic về phía mình.""",
    ('c1-route', 1): """Các router chạy OSPF giống một nhóm bạn cùng vẽ chung một tấm bản đồ. Ai cũng báo cho cả nhóm "tôi nối với ai, đường dài bao nhiêu". Nhờ đó ai cũng có cùng một bản đồ và tự tính được đường ngắn nhất. Muốn vào nhóm thì phải "nói cùng ngôn ngữ": cùng area, cùng timer, cùng mật khẩu.
Nếu OSPF không bật xác thực, một router lạ cắm vào mạng là có thể "vẽ bậy" lên tấm bản đồ chung đó.""",
    ('c1-route', 2): """BGP là cuốn "sổ chỉ đường" giữa các nhà mạng trên toàn Internet: mỗi nhà mạng tuyên bố "các dải IP này đi qua tôi". Khi bị DDoS, ta có thể nhờ nhà mạng chặn ngay từ cửa ngõ của họ (RTBH, Flowspec). Giống như nhờ công an chặn từ đầu cao tốc, thay vì tự đứng chắn ở cổng nhà.
Chuyện có thật: năm 2008, một nhà mạng ở Pakistan quảng bá nhầm dải IP của YouTube, khiến YouTube bị "kéo" đi và sập trên toàn thế giới khoảng hai tiếng.""",
    ('c1-transport', 0): """IP là địa chỉ tòa nhà, còn **port** là số phòng: 443 là phòng "web bảo mật", 22 là phòng "quản trị SSH". **Socket** gồm cả tòa nhà và số phòng của **cả hai bên**. Nhờ vậy, một máy chủ web phục vụ được hàng nghìn người cùng lúc qua cùng một phòng 443.
Khi điều tra, thấy máy kế toán mở kết nối ra cổng 4444 thì nên nhíu mày ngay: đó là cổng mặc định của nhiều công cụ tấn công.""",
    ('c1-transport', 1): """TCP giống một cuộc gọi điện có xác nhận. Đầu tiên là "Alo, nghe không?" – "Nghe, anh nghe tôi không?" – "Nghe" (**bắt tay 3 bước**). Sau đó mỗi đoạn nói được đánh số trang (**seq**), và bên kia báo lại "tôi đã nhận tới trang 301" (**ack**), nhờ vậy biết thiếu trang nào để gửi lại.
Tải file bị chập chờn giữa chừng mà file nhận được vẫn đúng từng byte: đó là nhờ seq và ack.""",
    ('c1-transport', 2): """Hãy nghĩ tới việc rót nước vào chai. Miệng chai nhỏ (bên nhận xử lý chậm) thì phải rót chậm lại: đó là **flow control**. Vòi nước chung của cả tòa nhà yếu (mạng đang nghẽn) thì ai cũng phải vặn nhỏ: đó là **congestion control**. TCP lúc đầu rót nhẹ tay rồi tăng dần, thấy tràn là giảm ngay.
Vì vậy, cùng một đường truyền 1 Gbps nhưng tải file từ máy chủ ở Mỹ vẫn chậm hơn ở Hà Nội: đường đi xa thì RTT dài.""",
    ('c1-transport', 3): """UDP giống gửi bưu thiếp: gửi là đi, không ai xác nhận đã nhận, nhưng nhanh. Vì thế nó hợp với gọi video, game và DNS. ICMP thì giống "phiếu báo của bưu điện": "không tìm thấy địa chỉ", "hàng quá khổ", "quá hạn giao".
Chuyện hay gặp: chặn toàn bộ ICMP cho "an toàn", rồi ping không chạy, traceroute không chạy, và cả PMTUD cũng hỏng theo.""",
    ('c1-services', 0): """Vào khách sạn, lễ tân cấp cho bạn số phòng (**IP**), chỉ chỗ thang máy (**gateway**) và quầy thông tin (**DNS**). Giờ giả sử có kẻ gian đứng ngay ở sảnh, nhanh tay "cấp phòng" trước lễ tân thật và chỉ bạn tới một thang máy giả. Từ đó mọi thứ bạn gửi đi đều qua tay hắn.
Chuyện có thật: một nhân viên cắm router Wi‑Fi ở nhà mang tới vào mạng công ty. Vô tình nó thành một rogue DHCP, và cả phòng mất mạng.""",
    ('c1-services', 1): """DNS là danh bạ điện thoại của Internet: bạn nhớ tên `vietcombank.com.vn`, còn máy tính cần số (IP). Resolver giống cô tổng đài viên tra danh bạ hộ bạn và nhớ kết quả trong một thời gian. Nếu ai đó lén sửa cuốn danh bạ của tổng đài (cache poisoning), cả công ty sẽ gọi nhầm số mà không ai hay.
Mã độc cũng rất thích dùng DNS để "nhắn tin" ra ngoài, vì gần như mạng nào cũng cho DNS đi qua.""",
    ('c1-services', 2): """Cả công ty gọi ra ngoài qua một số tổng đài chung. Bên ngoài chỉ thấy số tổng đài, còn tổng đài thì nhớ "máy lẻ nào đang gọi cho ai". NAT/PAT hoạt động y như vậy.
Khi điều tra mà không có sổ ghi của tổng đài (**log NAT có giờ và port**), bạn sẽ không biết người nào trong công ty đã gọi cuộc đó. Nhà mạng cũng gặp đúng chuyện này khi một IP public được hàng trăm thuê bao dùng chung.""",
    ('c1-services', 3): """HTTP là cuộc trò chuyện kiểu "cho tôi xin trang này" – "đây, trang đó đây". TLS là cái phong bì niêm phong bọc ngoài: người đưa thư biết thư gửi đi đâu (IP, SNI), nhưng không đọc được nội dung bên trong.
Vì thế firewall công ty vẫn chặn được facebook.com dù trang dùng HTTPS: nó đọc được cái tên ghi trong gói đầu tiên (SNI).""",
    ('c1-acl', 0): """ACL giống một anh bảo vệ cầm tờ quy định và **đọc từ trên xuống**. Gặp dòng nào khớp thì làm theo dòng đó rồi thôi, không đọc tiếp. Không khớp dòng nào thì mặc định **không cho vào**.
Ví dụ: dòng "cho mọi người vào" mà nằm trên dòng "cấm người lạ" thì dòng cấm không bao giờ có tác dụng.""",
    ('c1-acl', 1): """Thiết bị mạng mới mua giống ngôi nhà được giao kèm chìa khóa mặc định. Việc đầu tiên là thay khóa, đóng các cửa không dùng (Telnet, HTTP), và lắp camera ghi lại ai vào lúc nào (AAA, log).
Rất nhiều vụ chiếm router bắt đầu từ một thứ đơn giản: mật khẩu `admin/admin` và cổng Telnet mở thẳng ra Internet.""",
    ('c1-acl', 2): """Mỗi kiểu tấn công ở tầng 2 và tầng 3 đều có "thuốc đặc trị" riêng. Bài này giống một tủ thuốc: nhìn triệu chứng là biết nên dùng tính năng nào.
Ví dụ: cả VLAN bỗng nhận IP lạ, gateway lạ ⇒ nghĩ ngay tới rogue DHCP ⇒ thuốc là DHCP snooping.""",
    # ================================================================ Chặng 2
    ('s2-firewall', 0): """Firewall **stateless** giống anh bảo vệ chỉ nhìn thẻ: ai đeo thẻ "nhân viên" thì cho qua. Firewall **stateful** thì nhớ được "ai vừa đi ra ngoài", nên chỉ cho đúng người đó quay vào. Người lạ đeo thẻ giả "tôi đang quay về đây" vẫn bị chặn.
Ví dụ: ACK scan lọt qua được ACL stateless của router, nhưng bị firewall stateful chặn lại.""",
    ('s2-firewall', 1): """Một gói tin đi qua máy Linux giống hành khách đi qua sân bay. Đầu tiên là cửa vào (**PREROUTING**), rồi tới quầy hỏi "anh bay đi đâu?" (**định tuyến**). Sau đó hành khách hoặc ở lại thành phố này (**INPUT**), hoặc nối chuyến đi tiếp (**FORWARD**), và cuối cùng ra cổng (**POSTROUTING**).
Đặt rule nhầm trạm thì gói không bao giờ đi qua rule đó. Ví dụ: muốn chặn SSH vào chính máy chủ thì phải đặt rule ở INPUT, không phải FORWARD.""",
    ('s2-firewall', 2): """Rate-limit giống cái cửa xoay ở ga tàu: mỗi giây chỉ cho N người đi qua. **ipset** giống một danh sách đen có hàng nghìn cái tên mà bảo vệ tra được trong nháy mắt, thay vì đọc từng dòng.
Ví dụ thực tế: chặn 50 000 IP bằng 50 000 rule iptables thì máy chậm hẳn đi. Dùng 1 rule kèm 1 ipset thì gần như không ảnh hưởng gì.""",
    ('s2-attacks', 0): """Quét cổng giống kẻ trộm đi dọc dãy phố gõ cửa từng nhà. Có ba khả năng: cửa mở (**SYN/ACK**), có người nói vọng ra "không có ai" (**RST**), hoặc im lặng hoàn toàn (**bị lọc**). Kiểu khôn hơn là gõ nhẹ rồi bỏ đi trước khi chủ nhà ra mở cửa (**SYN scan**), để ít bị chú ý.
Ngoài thực tế, máy chủ nào mở ra Internet cũng sẽ bị quét chỉ sau vài phút.""",
    ('s2-attacks', 1): """Spoofing là ký tên người khác lên lá thư của mình. MITM là đứng ở giữa hai người, chuyển lời qua lại cho họ và đọc trộm hết.
Ví dụ kinh điển: kẻ gian dựng một mạng Wi‑Fi tên "Airport_Free_WiFi" ở sân bay. Ai kết nối vào thì toàn bộ traffic đều đi qua máy hắn.""",
    ('s2-attacks', 2): """Giả sử ai đó muốn phá một quán phở. Cách thứ nhất: thuê cả trăm người vào gọi món rồi bỏ đi, khiến khách thật không còn bàn (**SYN flood**). Cách thứ hai: giả danh nạn nhân gọi điện cho trăm quán khác, đặt giao trăm suất tới nhà nạn nhân, làm tắc cả con đường (**amplification**). Mỗi kiểu nhắm vào một thứ khác nhau: bàn ghế, nhân viên, hay con đường trước quán.
Phải nhận ra đúng kiểu DDoS thì mới chọn được đúng cách chặn.""",
    ('s2-attacks', 3): """Chống lũ thì phải đắp đê từ thượng nguồn: nước đã tràn vào nhà rồi thì đứng chắn ở cửa phòng cũng vô ích. Tấn công volumetric phải chặn từ phía nhà mạng; chỉ tấn công tầng ứng dụng mới cần tới WAF.
Rate-limit thì có nhiều kiểu đếm: theo từng phút cố định, theo cửa sổ trượt, hay theo kiểu "xô nước bị rò" (leaky bucket).""",
    ('s2-ids-waf', 0): """IDS giống camera an ninh: thấy trộm thì báo động, nhưng không ngăn được. IPS giống bảo vệ đứng ngay ở cửa: chặn được trộm, nhưng chặn nhầm khách thì cửa hàng mất khách.
Đánh giá chất lượng cảnh báo cũng giống đánh giá chuông báo cháy: kêu nhầm nhiều quá thì chẳng ai còn tin nó nữa.""",
    ('s2-ids-waf', 1): """Một rule Suricata giống bản mô tả nghi phạm gửi cho camera: đi từ đâu tới đâu, mặc áo gì (nội dung gói), đi cùng ai (luồng kết nối). Mô tả chung chung quá thì bắt nhầm cả phố; chi tiết quá thì nghi phạm thay áo là lọt.
Ví dụ: rule bắt chuỗi `union select` trong URL để phát hiện SQL injection.""",
    ('s2-ids-waf', 2): """WAF giống một nhân viên kiểm tra từng đơn đặt hàng gửi vào website. Thấy ô địa chỉ có lẫn câu "xóa toàn bộ kho hàng" thì chặn lại. Kẻ gian thì tìm cách viết tắt, viết hoa xen kẽ, hoặc mã hóa để lọt qua.
Dấu vết kinh điển trong log: chuỗi `' OR 1=1--` xuất hiện ở ô đăng nhập.""",
    ('s2-crypto', 0): """Khóa **đối xứng** giống két sắt một chìa: mở nhanh, nhưng hai bên phải trao chìa cho nhau trước. Khóa **bất đối xứng** giống hòm thư có khe: ai cũng bỏ thư vào được (khóa công khai), nhưng chỉ chủ nhà có chìa để mở (khóa riêng). **Hash** là vân tay của dữ liệu: đổi đúng một dấu chấm là vân tay khác hẳn.
Ví dụ: website tử tế không lưu mật khẩu của bạn. Nó chỉ lưu hash có thêm muối (salt).""",
    ('s2-crypto', 1): """Chứng chỉ số giống căn cước do công an (**CA**) cấp. Trình duyệt kiểm tra ba điều: đúng tên, còn hạn, và do một CA đáng tin cấp.
Ví dụ: đang dùng Wi‑Fi khách sạn mà trình duyệt báo "Your connection is not private" ở một trang quen thuộc, thì rất có thể có ai đó đang đứng giữa đường truyền.""",
    ('s2-crypto', 2): """VPN là một đường ống kín chạy xuyên qua Internet: người bên ngoài chỉ thấy cái ống, không thấy hàng bên trong. **Site-to-site** nối hai văn phòng với nhau; **SSL VPN** dành cho nhân viên làm việc ở nhà.
Chuyện hay gặp: VPN báo đã kết nối nhưng không vào được máy chủ nội bộ. Nguyên nhân thường là lệch subnet, NAT, hoặc MTU.""",
    # ================================================================ Chặng 3
    ('a3-pcap', 0): """File PCAP giống băng ghi hình camera giao thông: hàng triệu chiếc xe chạy qua, và việc của bạn là tua tới đúng đoạn cần xem. Display filter là câu lệnh kiểu "chỉ cho xem xe màu đỏ đi vào làn trái".
Ví dụ: filter `http.request.method == "POST"` lọc ra mọi lần người dùng gửi form lên web.""",
    ('a3-pcap', 1): """Capture filter là dặn camera "chỉ quay xe tải" ngay từ đầu để băng khỏi bị đầy; display filter là lọc khi xem lại băng. Lọc theo byte giống như nói "xe có ký hiệu đặc biệt ở vị trí thứ 13 trên biển số".
Ví dụ thực tế: bắt gói trên đường truyền 10 Gbps mà không lọc gì thì ổ cứng đầy chỉ trong vài phút.""",
    ('a3-pcap', 2): """Điều tra PCAP giống công việc của thám tử: nhìn toàn cảnh hiện trường trước, rồi khoanh vùng nghi phạm, sau cùng mới soi dấu vân tay. Đọc PCAP từ gói số 1 giống như đọc lần lượt từng trang sổ khách của khách sạn để tìm kẻ trộm: mất cả ngày mà dễ bỏ sót.""",
    ('a3-pcap2', 0): """Trong băng ghi, ARP spoofing có hai dấu hiệu rất dễ nhận. Một là có người cứ liên tục tự giới thiệu "tôi là gateway" dù không ai hỏi. Hai là cùng một khuôn mặt (MAC) xuất hiện với hai cái tên (IP).
Wireshark cũng tự cảnh báo trường hợp này bằng dòng "duplicate use of IP detected".""",
    ('a3-pcap2', 1): """Gặp một chuỗi ký tự lạ thì cũng giống gặp mật thư của học trò: trước khi giải, hãy nhìn xem nó được viết bằng "loại chữ" gì. Base64 hay có dấu `=` ở cuối; hex chỉ gồm 0–9 và a–f; URL encoding thì đầy dấu `%`.
Đoán sai loại encoding thì giải mãi cũng không ra.""",
    ('a3-pcap2', 2): """Phân tích DDoS trong capture giống kiểm đếm đám đông trước cổng: mỗi giây bao nhiêu người kéo tới (pps), họ đến từ bao nhiêu nơi (số IP nguồn), và mang theo thứ gì (kích thước gói, cổng).
Ví dụ: cổng nguồn 53, gói khoảng 3000 B, đến từ hàng nghìn nguồn khác nhau ⇒ gần như chắc chắn là DNS amplification.""",
    ('a3-log', 0): """Mỗi dòng log là một dòng trong sổ trực: lúc mấy giờ, ai, làm gì, kết quả ra sao. Đọc nhầm cột (lấy size làm status chẳng hạn) cũng tai hại như đọc nhầm cột "số tiền" thành "số tài khoản".
Ví dụ: `"POST /login HTTP/1.1" 401 532` nghĩa là có người thử đăng nhập và bị từ chối.""",
    ('a3-log', 1): """`grep`, `awk`, `sort`, `uniq` là bộ dao kéo của người đọc log: lọc dòng, cắt cột, đếm, rồi xếp hạng. Chuỗi lệnh `sort | uniq -c | sort -rn` trả lời được câu hỏi "ai gõ cửa nhiều nhất?" chỉ trong một giây, kể cả với file log cả triệu dòng.""",
    ('a3-log', 2): """Với mỗi lần ai đó thử "mở khóa" website, hãy hỏi ba câu: cửa có mở không (**status**), họ mang ra bao nhiêu đồ (**size**), và mất bao lâu (**time**).
Ví dụ: cùng là status 200, nhưng response to gấp 50 lần bình thường ⇒ nhiều khả năng SQL injection đã moi được dữ liệu ra ngoài.""",
    ('a3-log', 3): """Ghép chứng cứ cũng giống dựng lại một vụ án: camera ở cổng (firewall log), sổ khách (web log), lịch sử dùng chìa khóa phòng (auth.log). Chỉ có một nguồn thì mới là nghi ngờ. Ba nguồn khớp nhau cả về giờ lẫn về người thì mới đủ để kết luận.""",
    # ================================================================ Chặng 4
    ('r4-code', 0): """Mọi lỗ hổng kiểu injection đều chung một gốc: **dữ liệu khách nhập vào bị máy hiểu thành mệnh lệnh**. Giống một nhân viên đọc to tờ đơn khách viết: "Tên: Lan. Và chuyển hết tiền trong két cho tôi", rồi làm theo luôn cả câu sau.
SQL injection, command injection hay XSS chỉ khác nhau ở chỗ "ai" đọc nhầm mệnh lệnh: cơ sở dữ liệu, shell, hay trình duyệt.""",
    ('r4-code', 1): """Hãy lần theo một dòng nước bẩn: nó bắt nguồn từ đâu (**source**), chảy tới vòi uống nào (**sink**), và giữa đường có máy lọc **đúng loại** không (**sanitizer**).
Máy lọc cát không lọc được vi khuẩn. Tương tự, escape HTML không chống được SQL injection.""",
    ('r4-code', 2): """Bộ lọc kiểu "cấm chữ select" giống anh bảo vệ chỉ được dặn cấm người tên "Tuấn". Kẻ gian chỉ cần xưng là "TuẤn" hay "Tu-ấn" là qua.
Còn chứng minh lỗ hổng bằng một payload cụ thể giống đưa ra tấm ảnh chụp được tên trộm, thay vì nói "tôi nghĩ là có trộm".""",
    ('r4-infra', 0): """Reverse proxy giống lễ tân của cả tòa nhà: khách chỉ làm việc với lễ tân, lễ tân chia việc cho các phòng bên trong (backend) và từ chối những vị khách quấy rối (rate-limit).
Ví dụ thực tế: Nginx đứng trước ứng dụng, chặn mọi IP gửi quá 10 request mỗi giây vào trang `/login`.""",
    ('r4-infra', 1): """Máy chủ chạy chậm cũng giống quán ăn quá đông. Câu hỏi là quán đang thiếu gì: thiếu bếp (**CPU**), thiếu bàn (**RAM**, file descriptor), hay thiếu chỗ đậu xe (**conntrack**, socket)? Đo đúng chỗ thiếu thì mới chữa đúng bệnh.
Ví dụ: lỗi "Too many open files" là quán thiếu bàn, chứ không phải thiếu bếp.""",
    ('r4-infra', 2): """Máy ảo giống các căn hộ trong một chung cư: dùng chung móng nhà và đường điện (host), nhưng mỗi căn có cửa riêng (vSwitch, port group). Docker thì giống các phòng trong cùng một căn hộ: nhẹ và nhanh hơn, nhưng vách ngăn cũng mỏng hơn.
Bật promiscuous mode cho cả port group chẳng khác nào cho mọi VM "áp tai vào tường" nghe nhà hàng xóm.""",
    ('r4-design', 0): """Bảo vệ một ngân hàng không thể chỉ trông vào một cánh cửa. Phải có bảo vệ ở cổng, camera, két sắt, và quy trình hai người cùng mở két. Một lớp bị vượt qua thì vẫn còn các lớp khác.
Bài thi thiết kế được chấm đúng theo tinh thần này: mỗi loại tấn công đều cần đủ 3 lớp phòng thủ.""",
    ('r4-design', 1): """Mỗi loại DDoS có thuốc đặc trị riêng, và cũng có những "thuốc uống nhầm". Ví dụ: thêm máy chủ không cứu được một đường truyền đã nghẽn, cũng như mở thêm quầy thu ngân không giải quyết được cảnh kẹt xe trên đường tới siêu thị.""",
    ('r4-design', 2): """**Credential stuffing** giống kẻ gian nhặt được một xâu chìa khóa ở nơi khác (mật khẩu bị lộ từ website khác) rồi đi thử từng cửa. **IDOR** giống việc sửa số phòng trên thẻ từ, từ 101 thành 102, mà cửa vẫn mở.
Rất nhiều vụ lộ dữ liệu khách hàng bắt đầu chỉ từ việc đổi `id=1001` thành `id=1002` trên URL.""",
    # ================================================================ Chặng 5
    ('p5-python', 0): """Regex là cách **mô tả hình dạng** của đoạn chữ cần tìm, thay vì liệt kê từng giá trị. Giống như nói "tìm mọi biển số xe có dạng 2 số, 1 chữ, rồi 5 số".
Ví dụ: `\\d{1,3}(\\.\\d{1,3}){3}` bắt được mọi địa chỉ IPv4 xuất hiện trong log.""",
    ('p5-python', 1): """Mỗi nguồn log ghi giờ theo đồng hồ của riêng nó: web log ghi giờ Việt Nam, còn PCAP ghi giờ UTC, lệch nhau 7 tiếng. Không quy đổi về cùng một múi giờ thì bạn có thể kết luận một điều vô lý, kiểu như kẻ tấn công "đăng nhập trước cả khi khai thác".""",
    ('p5-python', 2): """Một file log 5 GB thì không thể đọc hết vào RAM một lần; phải đọc từng dòng, giống như uống nước từng ngụm. `Counter` giống một máy đếm khách tự động, còn `defaultdict` giống một cái tủ tự mở sẵn ngăn mới cho mỗi vị khách mới.""",
    ('p5-auto', 0): """Cảnh sát giao thông cần biết "có quá 20 xe vượt đèn đỏ trong **bất kỳ** 60 giây nào không", chứ không chỉ "trong phút 10:00 có bao nhiêu xe". Cửa sổ trượt luôn nhìn vào đúng 60 giây gần nhất, tính lùi từ chiếc xe vừa chạy qua.""",
    ('p5-auto', 1): """Bước này ghép các hàm nhỏ thành một báo cáo hoàn chỉnh, giống viết một biên bản: ai, bao nhiêu lần, từ lúc nào tới lúc nào, mức độ nghiêm trọng ra sao. Viết đúng mẫu thì người đọc, và cả máy chấm, hiểu được ngay.""",
    ('p5-auto', 2): """Tự động chặn IP giống cơ chế ngân hàng tự khóa thẻ khi bạn nhập sai PIN nhiều lần. Nó cần một danh sách trắng (đừng khóa nhầm thẻ của giám đốc), một thời hạn tự mở lại, và phải ghi log đầy đủ.
Chuyện có thật: một script chặn tự động chặn nhầm IP của chính load balancer, và cả website sập theo.""",
    ('p5-auto', 3): """Prometheus giống máy đo nhịp tim gắn cho máy chủ, Grafana là màn hình hiển thị, còn cảnh báo là cô y tá bấm chuông khi nhịp tim bất thường. Hàm `rate()` trong PromQL trả lời câu hỏi "mỗi giây tăng thêm bao nhiêu", thay vì "tổng cộng đã bao nhiêu".""",
    ('wbs1_net', 0): """Mạng máy tính giống hệ thống bưu điện nhiều lớp: tầng dưới lo chuyển phong bì trong cùng tòa nhà (Switch/MAC), tầng trên lo chọn tuyến đường liên tỉnh (Router/IP). Nếu không khóa cổng nội bộ (DAI, DHCP Snooping), ai trong tòa nhà cũng có thể giả danh bưu tá để đọc trộm thư.""",
    ('wbs1_net', 1): """Static Route giống việc bạn tự ghi cố định đường đi ra giấy, còn OSPF giống Google Maps tự cập nhật đường ngắn nhất khi có đoạn bị tắc. Khi chọn tuyến, Router luôn ưu tiên địa chỉ chi tiết hơn (prefix dài nhất) trước khi nhìn độ tin cậy của giao thức.""",
    ('wbs1_net', 2): """Đọc PCAP giống xem lại băng ghi âm từng câu chào hỏi giữa máy khách và máy chủ: TCP phải bắt tay 3 bước rồi mới nói chuyện, còn DNS là cuộc gọi hỏi số điện thoại. Khi thấy hàng loạt câu trả lời "không có số này" (NXDOMAIN), rất có thể có mã độc đang dò đường ra ngoài.""",
    ('wbs1_ddos', 0): """DDoS tầng 3/4 giống việc hàng trăm người gọi điện phá rối cùng lúc để làm nghẽn tổng đài: SYN Flood là nhấc máy rồi không nói gì làm kẹt hết line, còn Amplification là giả số điện thoại của nạn nhân để gọi đặt hàng hàng loạt khiến đồ giao dồn về một nhà.""",
    ('wbs1_ddos', 1): """Ba lỗ hổng OWASP kinh điển đều đến từ một thói quen xấu: tin mù quáng vào dữ liệu người dùng nhập. SQLi đánh vào cơ sở dữ liệu, XSS chạy mã trên trình duyệt nạn nhân, còn LFI lợi dụng đường dẫn tệp để đọc trộm file hệ thống.""",
    ('wbs2_os', 0): """Quản trị hệ điều hành giống làm quản gia cho tòa nhà: biết rõ có bao nhiêu cửa đang mở (`ss -tulnp`), ai có chìa khóa phòng nào (User/Group/quyền), và khóa chặt các cửa không dùng trước khi mở cửa đón khách.""",
    ('wbs2_apps', 0): """Bốn dịch vụ tầng ứng dụng là bộ máy vận hành hằng ngày: DHCP phát thẻ ra vào (IP), DNS là danh bạ tên miền, HTTP là quầy phục vụ web, còn NTP là đồng hồ chung để mọi camera (log) ghi đúng cùng một múi giờ.""",
    ('wbs2_auto', 0): """Khi phải kiểm tra hàng trăm cổng switch hoặc hàng chục máy chủ, làm bằng tay vừa chậm vừa dễ sót. Một đoạn script Bash/PowerShell hoặc Python vài chục dòng giúp bạn thu thập thông tin và phát hiện cổng mất an toàn chỉ trong một giây.""",
    ('netauto-01', 0): """Mini-SOAR giống hệ thống báo cháy tự động phun nước: thay vì chờ bảo vệ chạy bộ tới từng tầng để vặn van (mất 15 phút), cảm biến Suricata vừa thấy khói (`eve.json`) là gọi ngay Netmiko khóa cổng mạng của kẻ tấn công trong 3 giây — miễn là có danh sách trắng để không phun nước nhầm vào phòng máy chủ.""",
    ('netauto-02', 0): """ACL giống danh sách khách mời đặt ở cửa theo thứ tự từ trên xuống: bảo vệ thấy tên khớp dòng nào là quyết định ngay (First-match). Nếu dòng trên lỡ cho cả khu phố đi vào mà dòng dưới mới cấm một người thì dòng dưới vô tác dụng (Shadowing); tệ hơn, nếu lỡ cấm luôn thẻ của chính quản lý thì bạn tự nhốt mình ngoài cửa (Lockout).""",
    ('netauto-03', 0): """Kiểm toán tuân thủ bảo mật giống việc kiểm tra an toàn phòng cháy định kỳ theo bảng checklist chuẩn (CIS Benchmark): thay vì đợi cháy mới sửa, script Netmiko tự động đi một vòng xem thiết bị nào còn mở cửa sổ không khóa (Telnet, HTTP, SNMP mặc định) hay bị sửa lệch so với bản thiết kế gốc (Config Drift).""",
    ('netauto-04', 0): """Closed-Loop Verification giống việc bác sĩ kiểm tra phản ứng thuốc trên mô hình trước khi tiêm cho bệnh nhân và luôn chuẩn bị sẵn thuốc giải (Auto-Rollback). Nhờ vậy, hệ thống vừa tự động vá lỗi nhanh vừa đảm bảo dịch vụ lõi của doanh nghiệp không bao giờ bị đứt kết nối (Zero-Regression).""",
}


def apply(modules):
    missing = []
    for m in modules:
        for i, les in enumerate(m['lessons']):
            txt = PLAIN.get((m['id'], i))
            if txt:
                les['plain'] = txt.strip()
            else:
                missing.append(f"{m['id']}.{i}")
    assert not missing, f'missing plain intro: {missing}'
    extra = set(PLAIN) - {(m['id'], i) for m in modules for i in range(len(m['lessons']))}
    assert not extra, f'unknown plain keys: {extra}'
