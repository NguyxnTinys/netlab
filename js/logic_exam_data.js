/**
 * NETLAB Logic / IQ Mock Exam Dataset (45 phút – 40 câu – Thang đánh giá X/160)
 * 4 Phần:
 *  - P1: Tư duy Số học & Dữ liệu (10 câu)
 *  - P2: Tư duy Hình ảnh / Phi ngôn ngữ (10 câu – vẽ hình vector bằng SVG.js)
 *  - P3: Tư duy Suy luận Logic (10 câu)
 *  - P4: Tư duy Ngôn ngữ & Đọc hiểu Logic (10 câu)
 */
(function () {
    'use strict';

    // Bảng phân khoảng đánh giá ứng viên theo thang X/160 (chuẩn Wechsler SD = 15, Mean = 100)
    const IQ_TIERS = [
        {
            min: 145, max: 160,
            label: 'Đặc biệt xuất sắc (Thiên tài)',
            percentile: 'Top 0,1%',
            color: 'amber',
            badge: 'bg-amber-500/20 text-amber-300 border-amber-500/50',
            desc: 'Tư duy trừu tượng và tốc độ xử lý vượt trội ở mức hiếm gặp; giải quyết rất nhanh các bài toán phức tạp, phi cấu trúc.'
        },
        {
            min: 130, max: 144,
            label: 'Xuất sắc (Chuẩn Mensa)',
            percentile: 'Top 2%',
            color: 'cyan',
            badge: 'bg-cyan-500/20 text-cyan-300 border-cyan-500/50',
            desc: 'Khả năng phát hiện quy luật và suy luận logic cực kỳ nhạy bén; rất phù hợp R&D, Chiến lược, Data/AI, Management Trainee cấp tập đoàn.'
        },
        {
            min: 120, max: 129,
            label: 'Giỏi (Vượt trội)',
            percentile: 'Top 9%',
            color: 'emerald',
            badge: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/50',
            desc: 'Tư duy sắc bén, tiếp thu kiến thức mới nhanh, làm việc tốt dưới áp lực thời gian; nổi bật cho vị trí IT, Tài chính, Phân tích, Quản lý.'
        },
        {
            min: 110, max: 119,
            label: 'Khá (Trung bình cao)',
            percentile: 'Top 25%',
            color: 'sky',
            badge: 'bg-sky-500/20 text-sky-300 border-sky-500/50',
            desc: 'Năng lực nhận thức tốt, xử lý logic và dữ liệu chắc chắn; vượt ngưỡng sàn (cut-off) của đa số doanh nghiệp và tập đoàn lớn.'
        },
        {
            min: 95, max: 109,
            label: 'Trung bình (Chuẩn phổ thông)',
            percentile: 'Top 50%',
            color: 'slate',
            badge: 'bg-slate-700/60 text-slate-200 border-slate-600',
            desc: 'Mức tư duy tiêu chuẩn, đáp ứng tốt các công việc có quy trình rõ ràng; có thể cần thêm thời gian với bài toán mới hoàn toàn.'
        },
        {
            min: 85, max: 94,
            label: 'Trung bình thấp',
            percentile: 'Dưới TB',
            color: 'orange',
            badge: 'bg-orange-500/20 text-orange-300 border-orange-500/40',
            desc: 'Tốc độ nhận diện quy luật và suy luận logic còn chậm hoặc dễ nhầm khi bị ép thời gian; thường dưới ngưỡng sàn các vị trí phân tích cao.'
        },
        {
            min: 0, max: 84,
            label: 'Cần cải thiện / Chưa đạt sàn',
            percentile: 'Nhóm 16% thấp nhất',
            color: 'rose',
            badge: 'bg-rose-500/20 text-rose-300 border-rose-500/40',
            desc: 'Gặp khó khăn rõ rệt với tư duy trừu tượng và áp lực thời gian; nên ôn lại phương pháp nhận diện quy luật và làm quen đồng hồ bấm giờ.'
        }
    ];

    // Quy đổi điểm thô (0..40) sang điểm IQ chuẩn hóa X/160 (không nhân tuyến tính)
    function rawToIQ(correct, total) {
        const c = Math.max(0, Math.min(total, correct));
        // Anchor points (raw out of 40 -> IQ out of 160)
        const table = [
            [0, 65], [5, 70], [8, 74], [13, 84], [14, 85], [17, 94],
            [18, 95], [20, 100], [23, 109], [24, 110], [28, 119],
            [29, 120], [33, 129], [34, 130], [37, 144], [38, 145], [39, 152], [40, 160]
        ];
        const scaled = (c / total) * 40;
        for (let i = 0; i < table.length - 1; i++) {
            const [x0, y0] = table[i];
            const [x1, y1] = table[i + 1];
            if (scaled >= x0 && scaled <= x1) {
                const t = x1 === x0 ? 0 : (scaled - x0) / (x1 - x0);
                return Math.round(y0 + t * (y1 - y0));
            }
        }
        return 100;
    }

    function getTier(iq) {
        return IQ_TIERS.find((t) => iq >= t.min && iq <= t.max) || IQ_TIERS[IQ_TIERS.length - 1];
    }

    const EXAM = {
        id: 'iq-corp-45',
        title: 'Đề Test IQ Doanh Nghiệp Chuẩn 45 Phút',
        short: 'IQ-45P · X/160',
        durationMin: 45,
        parts: [
            {
                id: 'p1',
                title: 'Phần 1 – Tư duy Số học & Dữ liệu',
                short: 'Số học & Dữ liệu',
                suggestMin: 11,
                goal: 'Nhận diện quy luật dãy số, toán kinh doanh & đọc hiểu bảng số liệu',
                items: [
                    {
                        id: 'q1', num: 1, level: 'Dễ',
                        q: 'Tìm số thích hợp điền vào dấu `?` trong dãy số sau:',
                        code: '3,  6,  11,  18,  27,  ?',
                        options: ['36', '38', '40', '42'],
                        ans: 1,
                        exp: 'Hiệu giữa các số liên tiếp tăng dần: +3, +5, +7, +9 → tiếp theo +11 ⇒ 27 + 11 = 38.'
                    },
                    {
                        id: 'q2', num: 2, level: 'Dễ',
                        q: 'Tìm số thích hợp điền vào dấu `?` trong dãy số sau:',
                        code: '2,  10,  4,  20,  8,  40,  16,  ?',
                        options: ['32', '64', '80', '100'],
                        ans: 2,
                        exp: 'Hai dãy xen kẽ: dãy vị trí lẻ (2, 4, 8, 16) nhân 2; dãy vị trí chẵn (10, 20, 40, ?) nhân 2 ⇒ 80.'
                    },
                    {
                        id: 'q3', num: 3, level: 'Dễ',
                        q: 'Tìm số thích hợp điền vào dấu `?` trong dãy số sau:',
                        code: '2,  5,  11,  23,  47,  ?',
                        options: ['91', '93', '95', '97'],
                        ans: 2,
                        exp: 'Quy luật: số sau = số trước × 2 + 1 ⇒ 47 × 2 + 1 = 95.'
                    },
                    {
                        id: 'q4', num: 4, level: 'Trung bình',
                        q: 'Tìm số thích hợp điền vào dấu `?` trong dãy số sau:',
                        code: '0,  7,  26,  63,  124,  ?',
                        options: ['210', '215', '216', '224'],
                        ans: 1,
                        exp: 'Quy luật n³ − 1: 1³−1=0, 2³−1=7, 3³−1=26, 4³−1=63, 5³−1=124 ⇒ 6³ − 1 = 215.'
                    },
                    {
                        id: 'q5', num: 5, level: 'Trung bình',
                        q: 'Tìm số KHÔNG tuân theo quy luật trong dãy sau:',
                        code: '4,  9,  19,  39,  78,  159',
                        options: ['19', '39', '78', '159'],
                        ans: 2,
                        exp: 'Quy luật × 2 + 1: 4 → 9 → 19 → 39 → 79 → 159. Số 78 bị sai quy luật (đúng phải là 79).'
                    },
                    {
                        id: 'q6', num: 6, level: 'Trung bình',
                        q: 'Một sản phẩm đang bán với giá 500.000đ. Cửa hàng tăng giá lên 20%, sau đó lại giảm giá 20% dựa trên giá mới. Giá bán cuối cùng của sản phẩm là bao nhiêu?',
                        options: ['500.000đ', '480.000đ', '490.000đ', '460.000đ'],
                        ans: 1,
                        exp: 'Tăng 20%: 500.000 × 1,2 = 600.000đ. Giảm 20% trên giá mới: 600.000 × 0,8 = 480.000đ.'
                    },
                    {
                        id: 'q7', num: 7, level: 'Khá',
                        q: '5 máy in giống nhau in xong 500 trang trong 5 phút. Hỏi 10 máy in như vậy in xong 1.000 trang trong bao lâu?',
                        options: ['2,5 phút', '5 phút', '10 phút', '20 phút'],
                        ans: 1,
                        exp: '5 máy in 500 trang trong 5 phút ⇒ 1 máy in 100 trang trong 5 phút. Vậy 10 máy trong 5 phút in được 1.000 trang.'
                    },
                    {
                        id: 'q8', num: 8, level: 'Khá',
                        q: 'Cho bảng doanh thu (tỷ đồng) của hai chi nhánh. Trong Quý 3, tổng doanh thu của cả hai chi nhánh tăng bao nhiêu phần trăm so với tổng doanh thu Quý 1?',
                        table: {
                            headers: ['Thời gian', 'Chi nhánh A', 'Chi nhánh B'],
                            rows: [
                                ['Quý 1', '120', '80'],
                                ['Quý 2', '150', '100'],
                                ['Quý 3', '135', '125']
                            ]
                        },
                        options: ['20%', '25%', '30%', '35%'],
                        ans: 2,
                        exp: 'Tổng Quý 1 = 120 + 80 = 200. Tổng Quý 3 = 135 + 125 = 260. Tỷ lệ tăng = (260 − 200) / 200 = 30%.'
                    },
                    {
                        id: 'q9', num: 9, level: 'Khó',
                        q: 'Tìm số thích hợp thay cho dấu `?` trong ma trận số sau:',
                        table: {
                            headers: ['Cột 1', 'Cột 2', 'Cột 3'],
                            rows: [
                                ['4', '7', '15'],
                                ['6', '5', '17'],
                                ['8', '9', '?']
                            ]
                        },
                        options: ['23', '25', '26', '27'],
                        ans: 1,
                        exp: 'Quy luật theo hàng: (Cột 1 × 2) + Cột 2 = Cột 3. Kiểm tra: 4×2+7=15; 6×2+5=17 ⇒ 8×2+9 = 25.'
                    },
                    {
                        id: 'q10', num: 10, level: 'Rất khó',
                        q: 'Tìm số thích hợp điền vào dấu `?` trong dãy số sau:',
                        code: '1,  2,  4,  7,  13,  24,  44,  ?',
                        options: ['78', '81', '84', '88'],
                        ans: 1,
                        exp: 'Dãy Tribonacci (mỗi số bằng tổng 3 số liền trước): 1+2+4=7, 2+4+7=13, 4+7+13=24, 7+13+24=44 ⇒ 13+24+44 = 81.'
                    }
                ]
            },
            {
                id: 'p2',
                title: 'Phần 2 – Tư duy Hình ảnh & Không gian 3D',
                short: 'Hình ảnh & 3D',
                suggestMin: 12,
                goal: 'Ma trận Raven 3×3, dãy hình quy luật, gấp khối & hình chiếu 3D, tìm hình khác biệt',
                items: [
                    {
                        id: 'q11', num: 11, level: 'Dễ', tag: 'Dãy hình quy luật',
                        q: 'Quan sát dãy hình biến đổi dưới đây (xoay góc & đổi màu chấm tâm). Hình nào thích hợp điền vào ô `?`?',
                        visual: {
                            type: 'sequence',
                            cells: [
                                { kind: 'dial', angle: 0, dotFilled: true },
                                { kind: 'dial', angle: 90, dotFilled: false },
                                { kind: 'dial', angle: 180, dotFilled: true },
                                { kind: 'dial', angle: 270, dotFilled: false },
                                { questionMark: true }
                            ]
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'dial', angle: 0, dotFilled: true } },
                            { type: 'single', cell: { kind: 'dial', angle: 0, dotFilled: false } },
                            { type: 'single', cell: { kind: 'dial', angle: 90, dotFilled: true } },
                            { type: 'single', cell: { kind: 'dial', angle: 180, dotFilled: false } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 0,
                        exp: 'Sau mỗi bước, mũi tên xoay 90° theo chiều kim đồng hồ (0° → 90° → 180° → 270° → 0°) và chấm vàng ở tâm luân phiên đặc ↔ rỗng ⇒ bước 5 là mũi tên hướng lên (0°) + chấm đặc.'
                    },
                    {
                        id: 'q12', num: 12, level: 'Dễ', tag: 'Ma trận Raven 3×3',
                        q: 'Quan sát ma trận hình 3×3 kiểu Raven dưới đây. Chọn hình thích hợp nhất điền vào ô `?`:',
                        visual: {
                            type: 'raven3x3',
                            cells: [
                                { kind: 'shape', shape: 'circle', fill: 'solid', color: '#22d3ee' },
                                { kind: 'shape', shape: 'triangle', fill: 'hatch', color: '#22d3ee' },
                                { kind: 'shape', shape: 'square', fill: 'none', color: '#22d3ee' },

                                { kind: 'shape', shape: 'triangle', fill: 'none', color: '#22d3ee' },
                                { kind: 'shape', shape: 'square', fill: 'solid', color: '#22d3ee' },
                                { kind: 'shape', shape: 'circle', fill: 'hatch', color: '#22d3ee' },

                                { kind: 'shape', shape: 'square', fill: 'hatch', color: '#22d3ee' },
                                { kind: 'shape', shape: 'circle', fill: 'none', color: '#22d3ee' },
                                { questionMark: true }
                            ]
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'shape', shape: 'triangle', fill: 'none', color: '#22d3ee' } },
                            { type: 'single', cell: { kind: 'shape', shape: 'triangle', fill: 'solid', color: '#22d3ee' } },
                            { type: 'single', cell: { kind: 'shape', shape: 'triangle', fill: 'hatch', color: '#22d3ee' } },
                            { type: 'single', cell: { kind: 'shape', shape: 'circle', fill: 'solid', color: '#22d3ee' } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 1,
                        exp: 'Mỗi hàng và mỗi cột đều chứa đủ 3 hình (Tròn, Tam giác, Vuông) và đủ 3 kiểu tô (Đặc, Sọc chéo, Rỗng). Hàng 3 & Cột 3 đều thiếu Tam giác tô đặc ⇒ Hình B.'
                    },
                    {
                        id: 'q13', num: 13, level: 'Trung bình', tag: 'Dãy hình quy luật',
                        q: 'Quan sát dãy hình quy luật (tịnh tiến chấm xanh ở góc + tăng số chấm vàng ở tâm). Chọn hình điền vào ô `?`:',
                        visual: {
                            type: 'sequence',
                            cells: [
                                { kind: 'grid2x2_dots', corner: 0, count: 1 },
                                { kind: 'grid2x2_dots', corner: 1, count: 2 },
                                { kind: 'grid2x2_dots', corner: 2, count: 3 },
                                { kind: 'grid2x2_dots', corner: 3, count: 4 },
                                { questionMark: true }
                            ]
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'grid2x2_dots', corner: 1, count: 5 } },
                            { type: 'single', cell: { kind: 'grid2x2_dots', corner: 0, count: 4 } },
                            { type: 'single', cell: { kind: 'grid2x2_dots', corner: 0, count: 5 } },
                            { type: 'single', cell: { kind: 'grid2x2_dots', corner: 2, count: 5 } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 2,
                        exp: 'Chấm xanh di chuyển theo chiều kim đồng hồ qua 4 góc (Trên-Trái → Trên-Phải → Dưới-Phải → Dưới-Trái → quay lại Trên-Trái). Số chấm vàng tăng lần lượt 1, 2, 3, 4 → 5 ⇒ Hình C.'
                    },
                    {
                        id: 'q14', num: 14, level: 'Trung bình', tag: 'Ma trận Raven 3×3',
                        q: 'Tìm quy luật theo hàng ngang và cột dọc trong ma trận 3×3 sau để điền vào ô `?`:',
                        visual: {
                            type: 'raven3x3',
                            cells: [
                                { kind: 'count_shapes', shape: 'circle', count: 1, color: '#22d3ee' },
                                { kind: 'count_shapes', shape: 'circle', count: 2, color: '#22d3ee' },
                                { kind: 'count_shapes', shape: 'circle', count: 3, color: '#22d3ee' },

                                { kind: 'count_shapes', shape: 'triangle', count: 2, color: '#f59e0b' },
                                { kind: 'count_shapes', shape: 'triangle', count: 3, color: '#f59e0b' },
                                { kind: 'count_shapes', shape: 'triangle', count: 4, color: '#f59e0b' },

                                { kind: 'count_shapes', shape: 'square', count: 3, color: '#10b981' },
                                { kind: 'count_shapes', shape: 'square', count: 4, color: '#10b981' },
                                { questionMark: true }
                            ]
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'count_shapes', shape: 'square', count: 4, color: '#10b981' } },
                            { type: 'single', cell: { kind: 'count_shapes', shape: 'square', count: 5, color: '#10b981' } },
                            { type: 'single', cell: { kind: 'count_shapes', shape: 'triangle', count: 5, color: '#10b981' } },
                            { type: 'single', cell: { kind: 'count_shapes', shape: 'square', count: 5, color: '#22d3ee' } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 1,
                        exp: 'Mỗi hàng tăng thêm 1 hình từ trái sang phải (Hàng 1: 1-2-3 tròn xanh; Hàng 2: 2-3-4 tam giác vàng; Hàng 3: 3-4-5 hình vuông xanh lá) ⇒ Hình B.'
                    },
                    {
                        id: 'q15', num: 15, level: 'Khá', tag: 'Tìm hình khác biệt (Odd one out)',
                        q: 'Trong 4 hình dưới đây, có 3 hình chỉ là phép XOAY của cùng một vật thể trong mặt phẳng 2D. Tìm 1 hình KHÁC BIỆT (bị lật gương):',
                        visualOptions: [
                            { type: 'single', cell: { kind: 'f_shape', angle: 0, mirror: false } },
                            { type: 'single', cell: { kind: 'f_shape', angle: 90, mirror: false } },
                            { type: 'single', cell: { kind: 'f_shape', angle: 180, mirror: false } },
                            { type: 'single', cell: { kind: 'f_shape', angle: 90, mirror: true } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 3,
                        exp: 'Hình A (0°), B (xoay 90°), C (xoay 180°) đều có thể xoay trùng khít nhau trong mặt phẳng 2D. Hình D bị lật đối xứng gương (mirror), không thể xoay để trùng với 3 hình còn lại.'
                    },
                    {
                        id: 'q16', num: 16, level: 'Khá', tag: 'Ma trận Raven 3×3 (XOR)',
                        q: 'Trong ma trận 3×3 sau, Cột 3 được tạo ra từ quy luật kết hợp giữa Cột 1 và Cột 2 trên từng hàng. Chọn hình đúng cho ô `?`:',
                        visual: {
                            type: 'raven3x3',
                            cells: [
                                { kind: 'xor2x2', bits: [1, 0, 0, 1] },
                                { kind: 'xor2x2', bits: [1, 1, 0, 0] },
                                { kind: 'xor2x2', bits: [0, 1, 0, 1] },

                                { kind: 'xor2x2', bits: [0, 1, 1, 0] },
                                { kind: 'xor2x2', bits: [1, 1, 0, 0] },
                                { kind: 'xor2x2', bits: [1, 0, 1, 0] },

                                { kind: 'xor2x2', bits: [1, 0, 1, 0] },
                                { kind: 'xor2x2', bits: [1, 1, 0, 1] },
                                { questionMark: true }
                            ]
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'xor2x2', bits: [1, 1, 1, 1] } },
                            { type: 'single', cell: { kind: 'xor2x2', bits: [0, 1, 1, 1] } },
                            { type: 'single', cell: { kind: 'xor2x2', bits: [1, 0, 0, 1] } },
                            { type: 'single', cell: { kind: 'xor2x2', bits: [0, 1, 1, 0] } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 1,
                        exp: 'Quy luật phép XOR theo từng ô: chồng Cột 1 và Cột 2 lên nhau, ô nào chỉ sáng ở ĐÚNG 1 cột thì giữ sáng, sáng cả 2 hoặc tắt cả 2 thì thành tối. Hàng 3: [1,0,1,0] XOR [1,1,0,1] = [0,1,1,1] ⇒ Hình B.'
                    },
                    {
                        id: 'q17', num: 17, level: 'Khá', tag: 'Không gian 3D – Gấp khối lập phương',
                        q: 'Khi gấp hình trải phẳng bên dưới thành một khối lập phương kín (mặt có số hướng ra ngoài), khối lập phương 3D nào dưới đây là HỢP LỆ?',
                        visual: {
                            type: 'cube_net'
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'iso_cube', top: 1, left: 2, right: 4 } },
                            { type: 'single', cell: { kind: 'iso_cube', top: 1, left: 6, right: 3 } },
                            { type: 'single', cell: { kind: 'iso_cube', top: 3, left: 2, right: 5 } },
                            { type: 'single', cell: { kind: 'iso_cube', top: 1, left: 2, right: 3 } }
                        ],
                        options: ['Khối A', 'Khối B', 'Khối C', 'Khối D'],
                        ans: 3,
                        exp: 'Khi gấp hình chữ thập: các cặp mặt ĐỐI DIỆN nhau (không thể cùng thấy) là (1–6), (2–4) và (3–5). Khối A thấy cả 2 & 4 (loại); Khối B thấy cả 1 & 6 (loại); Khối C thấy cả 3 & 5 (loại). Chỉ Khối D (1–2–3) hợp lệ cả về cặp mặt lẫn chiều xoay 3D.'
                    },
                    {
                        id: 'q18', num: 18, level: 'Khá', tag: 'Tìm hình khác biệt (Odd one out)',
                        q: 'Tìm 1 hình KHÔNG tuân theo quy luật chung của 3 hình còn lại:',
                        visualOptions: [
                            { type: 'single', cell: { kind: 'poly_dots', sides: 3, dots: 3 } },
                            { type: 'single', cell: { kind: 'poly_dots', sides: 4, dots: 4 } },
                            { type: 'single', cell: { kind: 'poly_dots', sides: 5, dots: 5 } },
                            { type: 'single', cell: { kind: 'poly_dots', sides: 6, dots: 5 } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 3,
                        exp: 'Quy luật chung: số chấm tròn bên trong BẰNG đúng số cạnh của đa giác bên ngoài (Tam giác 3 chấm, Vuông 4 chấm, Ngũ giác 5 chấm). Hình D là Lục giác (6 cạnh) nhưng chỉ có 5 chấm ⇒ Hình D.'
                    },
                    {
                        id: 'q19', num: 19, level: 'Khó', tag: 'Không gian 3D – Hình chiếu',
                        q: 'Quan sát vật thể 3D ghép từ các khối lập phương nhỏ dưới đây (khối vàng nằm ở tầng 2). Hình chiếu từ trên xuống (Top View) nào biểu diễn đúng mặt bằng vật thể?',
                        visual: {
                            type: 'iso_blocks',
                            cubes: [
                                [0, 0, 0], [0, 0, 1],
                                [1, 0, 0], [2, 0, 0],
                                [0, 1, 0],
                                [0, 2, 0], [1, 2, 0]
                            ]
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'top_view_3x3', grid: [[2, 1, 1], [1, 0, 0], [1, 1, 0]] } },
                            { type: 'single', cell: { kind: 'top_view_3x3', grid: [[2, 1, 1], [0, 0, 1], [0, 1, 1]] } },
                            { type: 'single', cell: { kind: 'top_view_3x3', grid: [[1, 1, 2], [1, 0, 0], [1, 1, 0]] } },
                            { type: 'single', cell: { kind: 'top_view_3x3', grid: [[2, 1, 0], [1, 0, 0], [1, 1, 1]] } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 0,
                        exp: 'Nhìn từ trên xuống: hàng sau cùng có đủ 3 ô (ô góc trái cao tầng 2 màu vàng); hàng giữa chỉ có 1 ô bên trái; hàng trước có 2 ô (trái và giữa) ⇒ khớp chính xác Hình A.'
                    },
                    {
                        id: 'q20', num: 20, level: 'Rất khó', tag: 'Ma trận Raven 3×3 (Đa quy luật)',
                        q: 'Quan sát ma trận 3×3 kết hợp đồng thời 2 quy luật (hướng mũi tên + trạng thái chấm tròn). Chọn hình điền vào ô `?`:',
                        visual: {
                            type: 'raven3x3',
                            cells: [
                                { kind: 'arrow_dot', angle: 0, dotFilled: false },
                                { kind: 'arrow_dot', angle: 90, dotFilled: true },
                                { kind: 'arrow_dot', angle: 180, dotFilled: false },

                                { kind: 'arrow_dot', angle: 90, dotFilled: true },
                                { kind: 'arrow_dot', angle: 180, dotFilled: false },
                                { kind: 'arrow_dot', angle: 270, dotFilled: true },

                                { kind: 'arrow_dot', angle: 180, dotFilled: false },
                                { kind: 'arrow_dot', angle: 270, dotFilled: true },
                                { questionMark: true }
                            ]
                        },
                        visualOptions: [
                            { type: 'single', cell: { kind: 'arrow_dot', angle: 0, dotFilled: false } },
                            { type: 'single', cell: { kind: 'arrow_dot', angle: 0, dotFilled: true } },
                            { type: 'single', cell: { kind: 'arrow_dot', angle: 90, dotFilled: false } },
                            { type: 'single', cell: { kind: 'arrow_dot', angle: 270, dotFilled: false } }
                        ],
                        options: ['Hình A', 'Hình B', 'Hình C', 'Hình D'],
                        ans: 0,
                        exp: 'Theo cả hàng ngang và cột dọc: mũi tên xoay 90° theo chiều kim đồng hồ (↓ → ← → ↑) và chấm tròn luân phiên rỗng ↔ đặc (rỗng → đặc → rỗng). Vậy ô `?` là mũi tên hướng lên + chấm rỗng ⇒ Hình A.'
                    }
                ]
            },
            {
                id: 'p3',
                title: 'Phần 3 – Tư duy Suy luận Logic',
                short: 'Suy luận Logic',
                suggestMin: 12,
                goal: 'Tam đoạn luận, mệnh đề điều kiện, sắp xếp ràng buộc & logic tập hợp',
                items: [
                    {
                        id: 'q21', num: 21, level: 'Dễ',
                        q: 'Cho 2 tiền đề đúng:\n1) Tất cả các lập trình viên trong Công ty X đều biết tiếng Anh.\n2) Minh là lập trình viên trong Công ty X.\n\nKết luận nào sau đây CHẮC CHẮN ĐÚNG?',
                        options: [
                            'Minh biết tiếng Anh.',
                            'Tất cả người biết tiếng Anh đều là lập trình viên Công ty X.',
                            'Minh chỉ biết tiếng Anh.',
                            'Không có ai ngoài lập trình viên biết tiếng Anh.'
                        ],
                        ans: 0,
                        exp: 'Tam đoạn luận trực tiếp: Mọi A là B, Minh là A ⇒ Minh chắc chắn là B.'
                    },
                    {
                        id: 'q22', num: 22, level: 'Dễ',
                        q: 'Trong một cuộc thi chạy có 5 người: An, Bình, Chi, Dũng, Em.\n• An về đích trước Bình nhưng sau Chi.\n• Dũng về đích sau Bình nhưng trước Em.\n\nAi là người về đích ở vị trí THỨ 3?',
                        options: ['An', 'Bình', 'Chi', 'Dũng'],
                        ans: 1,
                        exp: 'Thứ tự về đích từ 1 đến 5: Chi → An → Bình → Dũng → Em. Vị trí thứ 3 là Bình.'
                    },
                    {
                        id: 'q23', num: 23, level: 'Dễ',
                        q: 'Cho phát biểu đúng: "Nếu trời mưa thì đường sẽ ướt."\nĐiều nào sau đây CHẮC CHẮN ĐÚNG?',
                        options: [
                            'Nếu đường ướt thì trời đang mưa.',
                            'Nếu trời không mưa thì đường không ướt.',
                            'Nếu đường không ướt thì trời không mưa.',
                            'Đường chỉ ướt khi trời mưa.'
                        ],
                        ans: 2,
                        exp: 'Theo luật mệnh đề phản đảo: (P → Q) tương đương logic với (¬Q → ¬P): Đường không ướt ⇒ Trời không mưa.'
                    },
                    {
                        id: 'q24', num: 24, level: 'Trung bình',
                        q: 'Cho 2 tiền đề đúng:\n1) Tất cả các quản lý đều tham gia họp giao ban.\n2) Một số nhân viên phòng Kinh doanh là quản lý.\n\nKết luận nào sau đây CHẮC CHẮN ĐÚNG?',
                        options: [
                            'Tất cả nhân viên phòng Kinh doanh đều tham gia họp giao ban.',
                            'Một số nhân viên phòng Kinh doanh tham gia họp giao ban.',
                            'Mọi người tham gia họp giao ban đều thuộc phòng Kinh doanh.',
                            'Không có nhân viên phòng Kinh doanh nào không tham gia họp giao ban.'
                        ],
                        ans: 1,
                        exp: 'Vì một số nhân viên Kinh doanh là quản lý, mà mọi quản lý đều họp giao ban ⇒ chắc chắn có một số nhân viên Kinh doanh tham gia họp giao ban.'
                    },
                    {
                        id: 'q25', num: 25, level: 'Trung bình',
                        q: 'Nếu ngày kia (2 ngày sau hôm nay) là Thứ Năm, thì HÔM QUA là thứ mấy?',
                        options: ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư'],
                        ans: 1,
                        exp: 'Ngày kia = Thứ Năm ⇒ Hôm nay = Thứ Ba ⇒ Hôm qua = Thứ Hai.'
                    },
                    {
                        id: 'q26', num: 26, level: 'Khá',
                        q: 'Có 5 phòng làm việc xếp hàng ngang đánh số 1 → 5 (trái sang phải) của 5 bộ phận: IT, HR, Sales, Marketing, Tài chính.\n• IT nằm ở giữa (phòng 3).\n• HR nằm ngay bên trái phòng Tài chính.\n• Sales nằm ở một trong hai đầu dãy (phòng 1 hoặc phòng 5).\n• Marketing nằm ngay bên phải phòng IT.\n\nHỏi bộ phận Sales ở phòng số mấy?',
                        options: ['Phòng 1', 'Phòng 2', 'Phòng 4', 'Phòng 5'],
                        ans: 3,
                        exp: 'Phòng 3 = IT ⇒ Phòng 4 = Marketing. Cặp 2 phòng liền nhau còn trống duy nhất cho HR (trái) & Tài chính (phải) là Phòng 1 & 2 ⇒ Phòng 5 = Sales.'
                    },
                    {
                        id: 'q27', num: 27, level: 'Khá',
                        q: 'Có 3 người A, B, C, trong đó chỉ có ĐÚNG 1 người làm vỡ cốc và chỉ có ĐÚNG 1 người nói thật (2 người còn lại nói dối):\n• A nói: "Tôi không làm vỡ."\n• B nói: "A làm vỡ."\n• C nói: "Tôi không làm vỡ."\n\nHỏi ai là người làm vỡ cốc?',
                        options: ['A', 'B', 'C', 'Không thể xác định'],
                        ans: 2,
                        exp: 'Thử 3 trường hợp: Nếu A vỡ → B và C cùng nói thật (loại). Nếu B vỡ → A và C cùng nói thật (loại). Nếu C vỡ → chỉ A nói thật, B và C nói dối (duy nhất thỏa mãn).'
                    },
                    {
                        id: 'q28', num: 28, level: 'Khá',
                        q: 'Một nhóm 40 ứng viên tham gia phỏng vấn. Có 25 người biết Python, 20 người biết SQL và 5 người không biết cả hai ngôn ngữ này. Hỏi có bao nhiêu ứng viên biết CẢ Python và SQL?',
                        options: ['5', '10', '15', '20'],
                        ans: 1,
                        exp: 'Số ứng viên biết ít nhất 1 ngôn ngữ = 40 − 5 = 35. Số người biết cả hai = 25 + 20 − 35 = 10.'
                    },
                    {
                        id: 'q29', num: 29, level: 'Khó',
                        q: 'Quy định công ty: "Để được thưởng quý, nhân viên phải hoàn thành 100% KPI VÀ không đi làm muộn quá 3 buổi."\nBiết rằng anh Nam KHÔNG được thưởng quý. Điều nào sau đây CHẮC CHẮN ĐÚNG?',
                        options: [
                            'Anh Nam không hoàn thành 100% KPI và đi làm muộn quá 3 buổi.',
                            'Anh Nam không hoàn thành 100% KPI hoặc đi làm muộn quá 3 buổi (hoặc cả hai).',
                            'Anh Nam hoàn thành 100% KPI nhưng đi làm muộn quá 3 buổi.',
                            'Anh Nam không hoàn thành 100% KPI.'
                        ],
                        ans: 1,
                        exp: 'Theo định luật De Morgan, phủ định của (A VÀ B) là (Không A HOẶC Không B, hoặc cả hai).'
                    },
                    {
                        id: 'q30', num: 30, level: 'Rất khó',
                        q: 'Trong một hộp tối có 10 đôi tất đen (20 chiếc), 8 đôi tất trắng (16 chiếc) và 6 đôi tất xanh (12 chiếc) để lẫn lộn, không phân biệt trái/phải. Cần lấy ngẫu nhiên ÍT NHẤT bao nhiêu chiếc tất để CHẮC CHẮN có ít nhất 1 đôi tất cùng màu?',
                        options: ['3 chiếc', '4 chiếc', '7 chiếc', '25 chiếc'],
                        ans: 1,
                        exp: 'Theo nguyên lý Dirichlet: trường hợp xấu nhất lấy 3 chiếc ra 3 màu khác nhau (đen, trắng, xanh). Chiếc thứ 4 chắc chắn trùng màu với 1 trong 3 chiếc đã lấy.'
                    }
                ]
            },
            {
                id: 'p4',
                title: 'Phần 4 – Tư duy Ngôn ngữ & Đọc hiểu Logic',
                short: 'Ngôn ngữ & Đọc hiểu',
                suggestMin: 10,
                goal: 'Tương quan từ vựng, đọc hiểu True/False/Cannot Say (kiểu SHL) & phản biện lập luận',
                items: [
                    {
                        id: 'q31', num: 31, level: 'Dễ',
                        q: 'Chọn từ thích hợp điền vào dấu `?`:',
                        code: 'Nhiệt kế : Nhiệt độ   ::   Tốc kế : ?',
                        options: ['Thời gian', 'Quãng đường', 'Tốc độ', 'Khối lượng'],
                        ans: 2,
                        exp: 'Quan hệ Dụng cụ đo : Đại lượng đo. Nhiệt kế đo nhiệt độ ⇒ Tốc kế đo tốc độ.'
                    },
                    {
                        id: 'q32', num: 32, level: 'Dễ',
                        q: 'Tìm từ KHÔNG cùng nhóm với 3 từ còn lại:',
                        options: ['Tam giác', 'Hình vuông', 'Hình tròn', 'Hình lập phương'],
                        ans: 3,
                        exp: 'Tam giác, Hình vuông, Hình tròn là hình học phẳng 2D; Hình lập phương là hình khối không gian 3D.'
                    },
                    {
                        id: 'q33', num: 33, level: 'Dễ',
                        q: 'Chọn từ thích hợp điền vào dấu `?`:',
                        code: 'Kiến trúc sư : Bản vẽ   ::   Nhạc sĩ : ?',
                        options: ['Nhạc cụ', 'Bản nhạc', 'Sân khấu', 'Khán giả'],
                        ans: 1,
                        exp: 'Quan hệ Người sáng tác : Tác phẩm trực tiếp tạo ra.'
                    },
                    {
                        id: 'q34', num: 34, level: 'Trung bình',
                        q: 'Chọn cặp từ có mối quan hệ tương tự nhất với cặp: "Hạn hán : Mất mùa"',
                        options: ['Sách : Thư viện', 'Mưa lớn : Ngập lụt', 'Bác sĩ : Bệnh nhân', 'Bút : Giấy'],
                        ans: 1,
                        exp: 'Quan hệ Nguyên nhân thiên tai : Hậu quả trực tiếp.'
                    },
                    {
                        id: 'q35', num: 35, level: 'Trung bình',
                        passage: 'Từ năm 2024, Công ty Alpha áp dụng mô hình làm việc kết hợp (hybrid), cho phép nhân viên toàn thời gian làm việc từ xa tối đa 2 ngày mỗi tuần. Chính sách này không áp dụng cho nhân viên thử việc trong 2 tháng đầu.',
                        q: 'Chỉ dựa vào đoạn văn trên, đánh giá phát biểu: "Nhân viên toàn thời gian của Công ty Alpha bắt buộc phải làm việc từ xa đúng 2 ngày mỗi tuần."',
                        options: ['Đúng (True)', 'Sai (False)', 'Không đủ thông tin (Cannot Say)'],
                        ans: 1,
                        exp: 'Đoạn văn ghi "cho phép... tối đa 2 ngày", trái nghĩa hoàn toàn với "bắt buộc... đúng 2 ngày" ⇒ Sai (False).'
                    },
                    {
                        id: 'q36', num: 36, level: 'Khá',
                        passage: 'Từ năm 2024, Công ty Alpha áp dụng mô hình làm việc kết hợp (hybrid), cho phép nhân viên toàn thời gian làm việc từ xa tối đa 2 ngày mỗi tuần. Chính sách này không áp dụng cho nhân viên thử việc trong 2 tháng đầu.',
                        q: 'Chỉ dựa vào đoạn văn trên, đánh giá phát biểu: "Năng suất làm việc tại Công ty Alpha đã tăng lên sau khi áp dụng mô hình hybrid."',
                        options: ['Đúng (True)', 'Sai (False)', 'Không đủ thông tin (Cannot Say)'],
                        ans: 2,
                        exp: 'Đoạn văn hoàn toàn không đề cập đến năng suất làm việc ⇒ Không đủ thông tin (Cannot Say).'
                    },
                    {
                        id: 'q37', num: 37, level: 'Khá',
                        passage: 'Mọi dự án công nghệ có ngân sách trên 2 tỷ đồng tại Tập đoàn Beta đều phải qua vòng thẩm định của Ban Giám đốc trước khi triển khai. Dự án X có ngân sách 1,5 tỷ đồng và đã được triển khai vào tháng 3.',
                        q: 'Chỉ dựa vào đoạn văn trên, đánh giá phát biểu: "Dự án X không phải qua vòng thẩm định của Ban Giám đốc."',
                        options: ['Đúng (True)', 'Sai (False)', 'Không đủ thông tin (Cannot Say)'],
                        ans: 2,
                        exp: 'Bẫy logic kinh điển của đề SHL: Đoạn văn chỉ khẳng định dự án > 2 tỷ bắt buộc thẩm định, không nói dự án ≤ 2 tỷ được miễn thẩm định ⇒ Không đủ thông tin.'
                    },
                    {
                        id: 'q38', num: 38, level: 'Khá',
                        q: 'Chọn từ thích hợp điền vào dấu `?`:',
                        code: 'Thư viện : Sách   ::   Bảo tàng : ?',
                        options: ['Vé vào cửa', 'Hiện vật', 'Hướng dẫn viên', 'Lịch sử'],
                        ans: 1,
                        exp: 'Thư viện là nơi lưu giữ, trưng bày sách ⇒ Bảo tàng là nơi lưu giữ, trưng bày Hiện vật.'
                    },
                    {
                        id: 'q39', num: 39, level: 'Khó',
                        passage: 'Lập luận: "Doanh số bán ô tô điện tại Thành phố M tăng 40% trong năm qua. Vì vậy, chắc chắn lượng khí thải giao thông tại Thành phố M đã giảm mạnh trong năm qua."',
                        q: 'Điểm yếu logic lớn nhất của lập luận trên là gì?',
                        options: [
                            'Không nêu rõ thương hiệu ô tô điện nào bán chạy nhất.',
                            'Chưa xét đến việc tổng số xe chạy xăng/dầu có giảm hay không, hoặc tỷ trọng xe điện còn quá nhỏ so với tổng phương tiện.',
                            'Giá điện có thể đã tăng trong năm qua.',
                            'Người dân Thành phố M thích đi xe máy hơn ô tô.'
                        ],
                        ans: 1,
                        exp: 'Tăng 40% doanh số xe điện không tự động suy ra tổng khí thải giảm mạnh nếu số xe xăng/dầu vẫn tăng hoặc tỷ lệ xe điện còn quá nhỏ.'
                    },
                    {
                        id: 'q40', num: 40, level: 'Rất khó',
                        passage: 'Trong một cuộc khảo sát 500 doanh nghiệp vừa và nhỏ, 60% cho biết họ đã sử dụng ít nhất một công cụ AI trong vận hành. Trong số các doanh nghiệp đã sử dụng AI, 50% dùng cho bộ phận Marketing, 40% dùng cho Chăm sóc khách hàng, và một số doanh nghiệp dùng cho cả hai bộ phận này.',
                        q: 'Kết luận nào sau đây CHẮC CHẮN ĐÚNG dựa trên đoạn thông tin trên?',
                        options: [
                            'Có đúng 150 doanh nghiệp dùng AI cho bộ phận Marketing.',
                            'Có 90% doanh nghiệp dùng AI cho Marketing hoặc Chăm sóc khách hàng.',
                            'Có 200 doanh nghiệp không dùng AI cho Marketing.',
                            'Có đúng 30 doanh nghiệp dùng AI cho cả Marketing và Chăm sóc khách hàng.'
                        ],
                        ans: 0,
                        exp: 'Số DN dùng AI = 60% × 500 = 300. Trong đó 50% dùng cho Marketing = 50% × 300 = 150 doanh nghiệp (chắc chắn đúng).'
                    }
                ]
            }
        ]
    };

    window.LOGIC_EXAM_DATA = { EXAM, IQ_TIERS, rawToIQ, getTier };
})();
