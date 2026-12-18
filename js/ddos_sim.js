/**
 * NETLAB – Interactive DDoS Layer 3/4 Network Topology & Live Wireshark Simulator
 * Mounted inside WBS I.2 (DDoS Layer 4, OWASP Top 10 & Checkpoint 1)
 */
(function () {
    'use strict';

    const VICTIM_IP = '10.10.20.10';
    const REFLECTOR_IP = '203.0.113.53';
    const FW_IP = '10.10.20.1';

    const SCENARIOS = {
        normal: {
            id: 'normal', label: '🟢 Normal Traffic', color: '#10b981',
            mitigationCmd: 'Không cần chặn — lưu lượng hợp lệ (TCP 3-way handshake & DNS bình thường)',
            quickFilter: 'tcp || dns',
            desc: 'Lưu lượng người dùng bình thường: TCP 3-way handshake hoàn tất (SYN → SYN,ACK → ACK), HTTP 200 OK và truy vấn DNS hợp lệ.',
            metrics: { off: { cpu: 14, bw: 18, syn: 6, pps: 120 }, on: { cpu: 14, bw: 18, syn: 6, pps: 120 } }
        },
        icmp: {
            id: 'icmp', label: '🔴 ICMP Flood', color: '#38bdf8',
            mitigationCmd: 'iptables -A INPUT -p icmp --icmp-type echo-request -m hashlimit --hashlimit-above 10/sec -j DROP',
            quickFilter: 'icmp.type == 8',
            desc: 'Botnet dội hàng loạt gói ICMP Echo Request kích thước lớn (1514B) làm nghẽn băng thông & CPU xử lý ngắt.',
            metrics: { off: { cpu: 89, bw: 940, syn: 12, pps: 48200 }, on: { cpu: 22, bw: 45, syn: 8, pps: 410 } }
        },
        udp: {
            id: 'udp', label: '🟠 UDP Flood', color: '#f59e0b',
            mitigationCmd: 'iptables -A INPUT -p udp -m limit --limit 50/sec -j ACCEPT && iptables -A INPUT -p udp -j DROP',
            quickFilter: 'udp || (icmp.type == 3 && icmp.code == 3)',
            desc: 'Bão gói UDP bắn vào các cổng ngẫu nhiên đang đóng → Server buộc phải sinh gói ICMP Type 3 Code 3 (Port Unreachable) phản hồi liên tục.',
            metrics: { off: { cpu: 84, bw: 880, syn: 10, pps: 41500 }, on: { cpu: 24, bw: 52, syn: 8, pps: 520 } }
        },
        syn: {
            id: 'syn', label: '🟣 TCP SYN Flood', color: '#f43f5e',
            mitigationCmd: 'sysctl -w net.ipv4.tcp_syncookies=1 net.core.somaxconn=4096',
            quickFilter: 'tcp.flags.syn == 1 && tcp.flags.ack == 0',
            desc: 'Attacker giả mạo IP nguồn gửi bão TCP SYN nhưng không bao giờ gửi ACK hoàn tất → bảng kết nối bán mở (SYN_RECV) bị tràn.',
            metrics: { off: { cpu: 92, bw: 210, syn: 4096, pps: 36800 }, on: { cpu: 28, bw: 65, syn: 42, pps: 1800 } }
        },
        amp: {
            id: 'amp', label: '🟡 DNS / NTP Amplification', color: '#eab308',
            mitigationCmd: 'Edge BCP38/uRPF + Drop UDP/53 response không khớp state + tắt Open Resolver / NTP monlist',
            quickFilter: 'dns.flags.response == 1 && frame.len > 512',
            desc: 'Attacker giả mạo Source IP = 10.10.20.10 (Victim), gửi truy vấn DNS ANY (84B) tới Open Resolver → phản hồi 3842B (gấp ~45×) dội thẳng vào Victim.',
            metrics: { off: { cpu: 95, bw: 1850, syn: 15, pps: 52400 }, on: { cpu: 26, bw: 70, syn: 9, pps: 620 } }
        }
    };

    const TAPS = {
        wan: { id: 'wan', iface: 'eth0', label: 'WAN ↔ Edge Firewall (eth0)', short: 'Tap: WAN → FW' },
        lan: { id: 'lan', iface: 'eth1', label: 'Edge Firewall ↔ Victim Server (eth1)', short: 'Tap: FW → Victim' },
        ref: { id: 'ref', iface: 'eth2', label: 'Open DNS/NTP Reflector ↔ Edge (eth2)', short: 'Tap: Reflector' }
    };

    let timer = null;
    let state = null;

    function esc(s) {
        return String(s == null ? '' : s)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function randIP(prefix) {
        return `${prefix}.${Math.floor(10 + Math.random() * 230)}`;
    }
    function randPort() {
        return Math.floor(32768 + Math.random() * 28000);
    }

    function makePacket(seq, tSec, scenario, tap, mitigated) {
        const t = tSec.toFixed(6);
        // Normal baseline traffic
        if (scenario === 'normal') {
            const r = seq % 4;
            const cli = randIP('172.16.5');
            const sp = 51000 + (seq % 900);
            if (r === 0) return {
                no: seq, time: t, src: cli, dst: VICTIM_IP, proto: 'TCP', len: 60, rowCls: 'norm',
                info: `${sp} → 443 [SYN] Seq=0 Win=64240 MSS=1460`,
                flags: { syn: 1, ack: 0 },
                layers: { l2: 'Ethernet II, Src: 00:50:56:a1:12:01, Dst: 00:50:56:b9:20:10', l3: `IPv4, Src: ${cli}, Dst: ${VICTIM_IP}, TTL=64`, l4: `TCP, Src Port: ${sp}, Dst Port: 443, Flags: 0x002 (SYN)` }
            };
            if (r === 1) return {
                no: seq, time: t, src: VICTIM_IP, dst: cli, proto: 'TCP', len: 60, rowCls: 'norm',
                info: `443 → ${sp} [SYN, ACK] Seq=0 Ack=1 Win=65160`,
                flags: { syn: 1, ack: 1 },
                layers: { l2: 'Ethernet II, Src: 00:50:56:b9:20:10, Dst: 00:50:56:a1:12:01', l3: `IPv4, Src: ${VICTIM_IP}, Dst: ${cli}, TTL=64`, l4: `TCP, Src Port: 443, Dst Port: ${sp}, Flags: 0x012 (SYN, ACK)` }
            };
            if (r === 2) return {
                no: seq, time: t, src: cli, dst: VICTIM_IP, proto: 'TCP', len: 54, rowCls: 'norm',
                info: `${sp} → 443 [ACK] Seq=1 Ack=1 Win=64240 (Handshake OK)`,
                flags: { syn: 0, ack: 1 },
                layers: { l2: 'Ethernet II, Src: 00:50:56:a1:12:01, Dst: 00:50:56:b9:20:10', l3: `IPv4, Src: ${cli}, Dst: ${VICTIM_IP}, TTL=64`, l4: `TCP, Src Port: ${sp}, Dst Port: 443, Flags: 0x010 (ACK)` }
            };
            return {
                no: seq, time: t, src: VICTIM_IP, dst: REFLECTOR_IP, proto: 'DNS', len: 74, rowCls: 'dns',
                info: 'Standard query 0x4b12 A api.netlab.local',
                flags: { dnsResp: 0 },
                layers: { l2: 'Ethernet II, Src: 00:50:56:b9:20:10, Dst: 00:50:56:ff:00:53', l3: `IPv4, Src: ${VICTIM_IP}, Dst: ${REFLECTOR_IP}, TTL=64`, l4: 'UDP, Src Port: 53411, Dst Port: 53, DNS Query: A api.netlab.local' }
            };
        }

        if (scenario === 'icmp') {
            if (mitigated && tap === 'lan' && seq % 5 !== 0) {
                return makePacket(seq, tSec, 'normal', tap, false);
            }
            const bot = randIP('198.51.100');
            const idHex = '0x' + (0x4a00 + (seq % 255)).toString(16);
            return {
                no: seq, time: t, src: bot, dst: VICTIM_IP, proto: 'ICMP', len: 1514, rowCls: 'icmp',
                info: `Echo (ping) request  id=${idHex}, seq=${seq}/256, ttl=54${mitigated && tap === 'wan' ? ' [DROPPED AT FW]' : ''}`,
                flags: { icmpType: 8, icmpCode: 0 },
                layers: {
                    l2: 'Ethernet II, Src: de:ad:be:ef:10:01, Dst: 00:50:56:b9:20:10',
                    l3: `IPv4, Src: ${bot}, Dst: ${VICTIM_IP}, Proto: ICMP (1), Total Length: 1500`,
                    l4: `ICMP Type: 8 (Echo Request), Code: 0, Data: 1472 bytes (Flood Payload)`
                }
            };
        }

        if (scenario === 'udp') {
            if (mitigated && tap === 'lan' && seq % 5 !== 0) {
                return makePacket(seq, tSec, 'normal', tap, false);
            }
            const bot = randIP('198.51.100');
            const dp = randPort();
            const sp = randPort();
            if (seq % 3 === 0 && !mitigated) {
                return {
                    no: seq, time: t, src: VICTIM_IP, dst: bot, proto: 'ICMP', len: 590, rowCls: 'warn',
                    info: `Destination unreachable (Port unreachable) [Type=3, Code=3]`,
                    flags: { icmpType: 3, icmpCode: 3 },
                    layers: {
                        l2: 'Ethernet II, Src: 00:50:56:b9:20:10, Dst: de:ad:be:ef:10:01',
                        l3: `IPv4, Src: ${VICTIM_IP}, Dst: ${bot}, Proto: ICMP (1)`,
                        l4: `ICMP Type: 3 (Destination Unreachable), Code: 3 (Port Unreachable) — UDP port ${dp} closed`
                    }
                };
            }
            return {
                no: seq, time: t, src: bot, dst: VICTIM_IP, proto: 'UDP', len: 1472, rowCls: 'udp',
                info: `${sp} → ${dp} Len=1430 (Random closed port)${mitigated && tap === 'wan' ? ' [DROPPED AT FW]' : ''}`,
                flags: { udp: 1 },
                layers: {
                    l2: 'Ethernet II, Src: de:ad:be:ef:10:02, Dst: 00:50:56:b9:20:10',
                    l3: `IPv4, Src: ${bot}, Dst: ${VICTIM_IP}, Proto: UDP (17), Len: 1458`,
                    l4: `UDP, Src Port: ${sp}, Dst Port: ${dp}, Length: 1438 (Garbage payload)`
                }
            };
        }

        if (scenario === 'syn') {
            if (mitigated && tap === 'lan' && seq % 4 === 0) {
                return makePacket(seq, tSec, 'normal', tap, false);
            }
            const spoof = randIP('192.0.2');
            const sp = randPort();
            if (seq % 3 === 0 && tap === 'lan') {
                return {
                    no: seq, time: t, src: VICTIM_IP, dst: spoof, proto: 'TCP', len: 60, rowCls: 'synack',
                    info: `80 → ${sp} [SYN, ACK] Seq=0 Ack=1 ${mitigated ? '(SYN-Cookie, no state)' : '(Half-open SYN_RECV!)'}`,
                    flags: { syn: 1, ack: 1 },
                    layers: {
                        l2: 'Ethernet II, Src: 00:50:56:b9:20:10, Dst: 00:50:56:00:00:01',
                        l3: `IPv4, Src: ${VICTIM_IP}, Dst: ${spoof} (Unreachable spoofed IP)`,
                        l4: `TCP, Src Port: 80, Dst Port: ${sp}, Flags: 0x012 (SYN, ACK) — ACK never arrives`
                    }
                };
            }
            return {
                no: seq, time: t, src: spoof, dst: VICTIM_IP, proto: 'TCP', len: 60, rowCls: 'syn',
                info: `${sp} → 80 [SYN] Seq=0 Win=1024 Len=0 (Spoofed Src IP)`,
                flags: { syn: 1, ack: 0 },
                layers: {
                    l2: 'Ethernet II, Src: de:ad:be:ef:20:09, Dst: 00:50:56:b9:20:10',
                    l3: `IPv4, Src: ${spoof} (SPOOFED), Dst: ${VICTIM_IP}, TTL=48`,
                    l4: `TCP, Src Port: ${sp}, Dst Port: 80, Flags: 0x002 (SYN), Window: 1024`
                }
            };
        }

        // DNS / NTP Amplification
        if (mitigated && tap === 'lan' && seq % 5 !== 0) {
            return makePacket(seq, tSec, 'normal', tap, false);
        }
        const tx = '0x' + (0x7b00 + (seq % 255)).toString(16);
        if (tap === 'ref' && seq % 2 === 1) {
            return {
                no: seq, time: t, src: VICTIM_IP, dst: REFLECTOR_IP, proto: 'DNS', len: 84, rowCls: 'udp',
                info: `Standard query ${tx} ANY isc.org OPT [SPOOFED SRC = VICTIM!]`,
                flags: { dnsResp: 0 },
                layers: {
                    l2: 'Ethernet II, Src: de:ad:be:ef:99:01, Dst: 00:50:56:ff:00:53',
                    l3: `IPv4, Src: ${VICTIM_IP} (SPOOFED BY ATTACKER!), Dst: ${REFLECTOR_IP}`,
                    l4: `UDP, Src Port: ${randPort()}, Dst Port: 53, DNS Query: ANY isc.org (EDNS0 4096B)`
                }
            };
        }
        return {
            no: seq, time: t, src: REFLECTOR_IP, dst: VICTIM_IP, proto: 'DNS', len: 3842, rowCls: 'amp',
            info: `Standard query response ${tx} ANY isc.org (45.7× Amplification!)${mitigated && tap === 'wan' ? ' [DROPPED AT FW]' : ''}`,
            flags: { dnsResp: 1 },
            layers: {
                l2: 'Ethernet II, Src: 00:50:56:ff:00:53, Dst: 00:50:56:b9:20:10',
                l3: `IPv4, Src: ${REFLECTOR_IP} (Open Resolver), Dst: ${VICTIM_IP}, Fragmented IPv4`,
                l4: `UDP, Src Port: 53, Dst Port: ${randPort()}, DNS Response (dns.flags.response == 1), 3842 bytes — NO matching query from victim!`
            }
        };
    }

    function matchesFilter(pkt, rawFilter) {
        const f = (rawFilter || '').trim().toLowerCase();
        if (!f) return true;
        if (f === 'icmp.type == 8') return pkt.flags.icmpType === 8;
        if (f === 'udp || (icmp.type == 3 && icmp.code == 3)') return pkt.proto === 'UDP' || (pkt.flags.icmpType === 3 && pkt.flags.icmpCode === 3);
        if (f === 'tcp.flags.syn == 1 && tcp.flags.ack == 0') return pkt.flags.syn === 1 && pkt.flags.ack === 0;
        if (f === 'dns.flags.response == 1 && frame.len > 512') return pkt.flags.dnsResp === 1 && pkt.len > 512;
        if (f === 'tcp || dns') return pkt.proto === 'TCP' || pkt.proto === 'DNS';
        const hay = `${pkt.src} ${pkt.dst} ${pkt.proto} ${pkt.len} ${pkt.info}`.toLowerCase();
        return f.split(/\s+/).every((tok) => hay.includes(tok));
    }

    function buildTsharkCli(packets, tapId, filterStr, sc) {
        const iface = (TAPS[tapId] && TAPS[tapId].iface) || 'eth1';
        const f = (filterStr || '').trim();
        const cmd = f ? `tshark -i ${iface} -Y "${f}"` : `tshark -i ${iface}`;
        const lines = packets.slice(-18).map((p) => {
            const no = String(p.no).padStart(4, ' ');
            const src = String(p.src).padEnd(15, ' ');
            const dst = String(p.dst).padEnd(15, ' ');
            const proto = String(p.proto).padEnd(5, ' ');
            const len = String(p.len).padStart(4, ' ');
            return `${no} ${p.time} ${src} -> ${dst} ${proto} ${len} ${p.info}`;
        });
        const body = lines.length ? lines.join('\n') : `(0 packets matched filter "${f}")`;
        const hintCmd = `tshark -r capture.pcap -Y "${sc.quickFilter}" -T fields -e ip.src -e ip.dst | sort | uniq -c | sort -nr | head`;
        return { cmd, text: `$ ${cmd}\nCapturing on '${iface}' (${TAPS[tapId].label})\n${body}\n\n# Lệnh thống kê Top IP nhanh trong thực tế:\n$ ${hintCmd}` };
    }

    function buildSystemLogs(sc, mitigated) {
        if (sc === 'normal') {
            return `$ ss -tan state syn-recv | wc -l\n4\n\n$ tshark -i eth1 -c 20 -q -z io,phs\n  eth:ip:tcp:http    frames:15  bytes:4280\n  eth:ip:udp:dns     frames:5   bytes:512\n\n$ tail -n 1 /var/log/suricata/eve.json\n{"event_type":"stats","alert_count":0,"status":"normal"}`;
        }
        if (sc === 'icmp') {
            return mitigated
                ? `$ iptables -nvL INPUT | grep icmp\n 47812  72M DROP  icmp -- * * 0.0.0.0/0 0.0.0.0/0 icmptype 8 limit: above 10/sec\n\n$ dmesg | tail -n 1\n[84312.11] netfilter: ICMP echo-request rate-limit active, CPU recovered (22%).`
                : `$ tshark -r capture.pcap -Y "icmp.type == 8" | wc -l\n48210\n\n$ mpstat -P ALL 1 1\nCPU %usr %sys %soft %idle\nall  4.2 12.1  72.8  10.9   <-- %soft IRQ tăng vọt do bão ICMP!\n\n$ tail -n 1 /var/log/suricata/eve.json\n{"event_type":"alert","proto":"ICMP","dest_ip":"${VICTIM_IP}","alert":{"signature":"ET DOS ICMP Flood Detected","severity":1}}`;
        }
        if (sc === 'udp') {
            return mitigated
                ? `$ iptables -nvL INPUT | grep udp\n 41020  60M DROP  udp -- * * 0.0.0.0/0 0.0.0.0/0 /* UDP Flood Shield */\n\n$ ss -u -a | wc -l\n12 (Traffic normalized)`
                : `$ tshark -r capture.pcap -Y "icmp.type == 3 && icmp.code == 3" | wc -l\n13840   <-- Server đang tốn CPU trả ICMP Port Unreachable!\n\n$ netstat -su | grep -E "packet receive|unknown port"\n    41502 packets to unknown port received\n\n$ tail -n 1 /var/log/suricata/eve.json\n{"event_type":"alert","proto":"UDP","dest_ip":"${VICTIM_IP}","alert":{"signature":"ET DOS UDP Random Port Flood","severity":1}}`;
        }
        if (sc === 'syn') {
            return mitigated
                ? `$ sysctl net.ipv4.tcp_syncookies\nnet.ipv4.tcp_syncookies = 1\n\n$ ss -tan state syn-recv | wc -l\n42   <-- SYN backlog đã được giải phóng nhờ SYN Cookies!\n\n$ dmesg | tail -n 1\n[84290.44] TCP: request_sock_TCP: Possible SYN flooding on port 80. Sending cookies.`
                : `$ ss -tan state syn-recv | head -n 4\nState     Recv-Q Send-Q Local Address:Port  Peer Address:Port\nSYN-RECV  0      0      ${VICTIM_IP}:80     192.0.2.101:44812\nSYN-RECV  0      0      ${VICTIM_IP}:80     192.0.2.102:44813\nSYN-RECV  0      0      ${VICTIM_IP}:80     192.0.2.103:44814\n\n$ ss -tan state syn-recv | wc -l\n4096   <-- ĐẦY BẢNG SYN BACKLOG!\n\n$ netstat -s | grep -i "SYNs to LISTEN"\n    18920 SYNs to LISTEN sockets dropped`;
        }
        // amp
        return mitigated
            ? `$ iptables -nvL FORWARD | grep "spt:53"\n 51920 198M DROP  udp -- eth0 * 0.0.0.0/0 ${VICTIM_IP} udp spt:53 /* Drop unsolicited DNS Amp */\n\n$ ip route get ${VICTIM_IP} from ${VICTIM_IP} iif eth0\nRTNETLINK answers: Invalid cross-device link (uRPF / BCP38 active)`
            : `$ tshark -r capture.pcap -Y "dns.flags.response == 1 && frame.len > 512" | head -n 2\n  802 0.003890 ${REFLECTOR_IP} -> ${VICTIM_IP} DNS 3842 Standard query response ANY isc.org\n  803 0.004012 ${REFLECTOR_IP} -> ${VICTIM_IP} DNS 3842 Standard query response ANY isc.org\n\n$ iftop -i eth1 -t -s 2 | grep Total\nTotal receive rate:   1.85 Gb   <-- Bão hòa băng thông downlink (45.7x Amp)!\n\n$ tail -n 1 /var/log/suricata/eve.json\n{"event_type":"alert","src_ip":"${REFLECTOR_IP}","dest_ip":"${VICTIM_IP}","alert":{"signature":"ET DOS DNS ANY Amplification Response","severity":1}}`;
    }

    function renderTopologySvg(sc, tap, running, mitigated) {
        const scObj = SCENARIOS[sc];
        const col = scObj.color;
        const ampActive = sc === 'amp';
        const lanBlocked = mitigated && sc !== 'normal';

        const tapBadge = (id, x, y, text) => {
            const act = tap === id;
            return `<g class="ddos-tap ${act ? 'active' : ''}" data-sim-tap="${id}" style="cursor:pointer">
                <rect x="${x - 52}" y="${y - 12}" width="104" height="24" rx="12" fill="${act ? '#083344' : '#0f172a'}" stroke="${act ? '#22d3ee' : '#334155'}" stroke-width="${act ? 2 : 1.3}"/>
                <text x="${x}" y="${y + 4}" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="10" font-weight="700" fill="${act ? '#67e8f9' : '#94a3b8'}">🔍 ${text}</text>
            </g>`;
        };

        return `<svg viewBox="0 0 760 210" class="w-full h-auto block select-none" role="img" aria-label="DDoS Layer 4 Network Topology">
            <defs>
                <filter id="ddos-glow"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
            </defs>

            <!-- Links -->
            <!-- Botnet -> Edge FW (Direct) -->
            <line x1="150" y1="138" x2="365" y2="138" stroke="${!ampActive ? col : '#334155'}" stroke-width="${!ampActive ? 3 : 1.5}" stroke-dasharray="${!ampActive && running ? '8,6' : ''}" class="${!ampActive && running ? 'ddos-flow' : ''}" opacity="${!ampActive ? 0.9 : 0.4}"/>

            <!-- Botnet -> Reflector (Spoofed Query) -->
            <path d="M 105 104 Q 150 42 290 42" fill="none" stroke="${ampActive ? '#f59e0b' : '#334155'}" stroke-width="${ampActive ? 2.5 : 1.3}" stroke-dasharray="${ampActive && running ? '6,5' : '4,4'}" class="${ampActive && running ? 'ddos-flow' : ''}" opacity="${ampActive ? 0.95 : 0.35}"/>

            <!-- Reflector -> Edge FW (Amplified 45x!) -->
            <path d="M 415 42 Q 445 85 430 104" fill="none" stroke="${ampActive ? '#eab308' : '#334155'}" stroke-width="${ampActive ? 4.5 : 1.3}" stroke-dasharray="${ampActive && running ? '10,5' : ''}" class="${ampActive && running ? 'ddos-flow' : ''}" opacity="${ampActive ? 1 : 0.35}"/>

            <!-- Edge FW -> Victim Server -->
            <line x1="485" y1="138" x2="615" y2="138" stroke="${lanBlocked ? '#10b981' : col}" stroke-width="${lanBlocked ? 2 : 3.5}" stroke-dasharray="${running ? '8,6' : ''}" class="${running ? 'ddos-flow' : ''}"/>

            <!-- Animated Packet Dots -->
            ${running && !ampActive ? `<circle r="5" fill="${col}" filter="url(#ddos-glow)"><animateMotion dur="0.9s" repeatCount="indefinite" path="M 150 138 L 365 138"/></circle>` : ''}
            ${running && ampActive ? `
                <circle r="4" fill="#f59e0b"><animateMotion dur="1.1s" repeatCount="indefinite" path="M 105 104 Q 150 42 290 42"/></circle>
                <circle r="7" fill="#eab308" filter="url(#ddos-glow)"><animateMotion dur="0.7s" repeatCount="indefinite" path="M 415 42 Q 445 85 430 104"/></circle>
            ` : ''}
            ${running ? `<circle r="${lanBlocked ? 3.5 : 5.5}" fill="${lanBlocked ? '#10b981' : col}" filter="url(#ddos-glow)"><animateMotion dur="${lanBlocked ? '1.8s' : '0.75s'}" repeatCount="indefinite" path="M 485 138 L 615 138"/></circle>` : ''}

            <!-- Nodes -->
            <!-- 1. Botnet / Attacker -->
            <g class="ddos-node" data-sim-tap="wan" style="cursor:pointer">
                <rect x="20" y="104" width="130" height="68" rx="12" fill="#111c33" stroke="${sc === 'normal' ? '#10b981' : '#f43f5e'}" stroke-width="1.8"/>
                <text x="85" y="128" text-anchor="middle" font-size="18">${sc === 'normal' ? '💻' : '☠️'}</text>
                <text x="85" y="146" text-anchor="middle" font-family="Inter,sans-serif" font-size="11.5" font-weight="700" fill="#f1f5f9">${sc === 'normal' ? 'Users (LAN/WAN)' : 'Botnet / Attacker'}</text>
                <text x="85" y="161" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="#94a3b8">${sc === 'normal' ? '172.16.5.x' : '198.51.100.x / Spoof'}</text>
            </g>

            <!-- 2. Open DNS/NTP Reflector -->
            <g class="ddos-node" data-sim-tap="ref" style="cursor:pointer" opacity="${ampActive ? 1 : 0.6}">
                <rect x="290" y="14" width="145" height="56" rx="10" fill="#111c33" stroke="${ampActive ? '#eab308' : '#334155'}" stroke-width="${ampActive ? 2 : 1.3}"/>
                <text x="362" y="36" text-anchor="middle" font-family="Inter,sans-serif" font-size="11" font-weight="700" fill="${ampActive ? '#fde047' : '#cbd5e1'}">🌐 Open DNS/NTP</text>
                <text x="362" y="52" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="#94a3b8">${REFLECTOR_IP} (UDP 53)</text>
            </g>

            <!-- 3. Edge Firewall / Router -->
            <g class="ddos-node" data-sim-tap="lan" style="cursor:pointer">
                <rect x="365" y="104" width="120" height="68" rx="12" fill="#111c33" stroke="${mitigated ? '#10b981' : '#38bdf8'}" stroke-width="2"/>
                <text x="425" y="128" text-anchor="middle" font-size="17">${mitigated ? '🛡️' : '🧱'}</text>
                <text x="425" y="146" text-anchor="middle" font-family="Inter,sans-serif" font-size="11.5" font-weight="700" fill="#f1f5f9">Edge Firewall</text>
                <text x="425" y="161" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="${mitigated ? '#34d399' : '#94a3b8'}">${mitigated ? 'SHIELD ON' : FW_IP}</text>
            </g>

            <!-- 4. Victim Web Server -->
            <g class="ddos-node" data-sim-tap="lan" style="cursor:pointer">
                <rect x="615" y="104" width="128" height="68" rx="12" fill="#111c33" stroke="${!lanBlocked && sc !== 'normal' ? '#f43f5e' : '#10b981'}" stroke-width="2"/>
                <text x="679" y="128" text-anchor="middle" font-size="17">🖥️</text>
                <text x="679" y="146" text-anchor="middle" font-family="Inter,sans-serif" font-size="11.5" font-weight="700" fill="#f1f5f9">Victim Server</text>
                <text x="679" y="161" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="#38bdf8">${VICTIM_IP}</text>
            </g>

            <!-- Clickable Wireshark Capture Tap Badges -->
            ${tapBadge('wan', 256, 178, 'Tap WAN')}
            ${tapBadge('ref', 515, 42, 'Tap Reflector')}
            ${tapBadge('lan', 550, 178, 'Tap Victim')}
        </svg>`;
    }

    function stop() {
        if (timer) { clearInterval(timer); timer = null; }
    }

    function mount(container) {
        if (!container) return;
        stop();

        state = {
            scenario: 'syn',
            tap: 'lan',
            running: true,
            mitigated: false,
            filter: '',
            tab: 'pcap', // 'pcap' | 'logs'
            seq: 0,
            t0: Date.now(),
            packets: [],
            selectedNo: null
        };

        // Pre-seed 6 packets immediately so the table is alive on first view
        for (let i = 0; i < 6; i++) {
            state.seq++;
            state.packets.push(makePacket(state.seq, i * 0.00112, state.scenario, state.tap, state.mitigated));
        }
        state.selectedNo = state.packets[0].no;

        function renderAll() {
            const sc = SCENARIOS[state.scenario];
            const m = state.mitigated ? sc.metrics.on : sc.metrics.off;
            const filtered = state.packets.filter((p) => matchesFilter(p, state.filter));
            const sel = filtered.find((p) => p.no === state.selectedNo) || filtered[filtered.length - 1] || null;
            if (sel) state.selectedNo = sel.no;
            const tsharkOut = buildTsharkCli(filtered, state.tap, state.filter, sc);

            const scBtns = Object.values(SCENARIOS).map((s) =>
                `<button type="button" class="ddos-sc-btn ${state.scenario === s.id ? 'active' : ''}" data-sim-sc="${s.id}">${s.label}</button>`
            ).join('');

            const rows = filtered.slice(-18).map((p) =>
                `<tr class="ddos-pkt-row ${p.rowCls} ${sel && sel.no === p.no ? 'selected' : ''}" data-sim-pkt="${p.no}">
                    <td class="font-mono">${p.no}</td>
                    <td class="font-mono">${p.time}</td>
                    <td class="font-mono">${esc(p.src)}</td>
                    <td class="font-mono">${esc(p.dst)}</td>
                    <td class="font-mono font-bold">${esc(p.proto)}</td>
                    <td class="font-mono text-right">${p.len}</td>
                    <td class="font-mono truncate max-w-[300px]">${esc(p.info)}</td>
                </tr>`
            ).join('');

            const gauge = (label, val, unit, pct, danger) =>
                `<div class="ddos-gauge">
                    <div class="flex justify-between text-[11px]"><span class="text-slate-400">${label}</span><span class="font-mono font-bold ${danger ? 'text-rose-400' : 'text-emerald-300'}">${val}${unit}</span></div>
                    <div class="h-1.5 rounded bg-slate-800 overflow-hidden mt-1"><div class="h-full ${danger ? 'bg-rose-500' : 'bg-emerald-400'}" style="width:${Math.min(100, pct)}%"></div></div>
                </div>`;

            container.innerHTML = `
            <div class="ddos-sim-box rounded-2xl border border-cyan-500/35 bg-slate-950/80 p-4 space-y-3.5">
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <div>
                        <div class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-bold">🔬 Interactive Simulator · Topo Mạng &amp; Bắt gói Wireshark</div>
                        <div class="text-xs text-slate-400 mt-0.5">Chọn kịch bản tấn công, click các điểm <strong>🔍 Tap</strong> trên mô hình mạng để đặt đầu dò bắt gói, thử lọc Display Filter và bật phòng thủ.</div>
                    </div>
                    <div class="flex flex-wrap items-center gap-1.5">
                        <button type="button" class="btn-secondary text-xs py-1 px-2.5" data-sim-act="toggle-run">${state.running ? '⏸ Tạm dừng' : '▶ Bắt gói'}</button>
                        <button type="button" class="btn-secondary text-xs py-1 px-2.5" data-sim-act="clear">🧹 Xóa</button>
                        <button type="button" class="text-xs py-1 px-3 rounded-lg font-bold border ${state.mitigated ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/50' : 'bg-slate-900 text-slate-300 border-slate-700 hover:border-cyan-500'}" data-sim-act="toggle-mit">
                            🛡️ Phòng thủ: ${state.mitigated ? 'BẬT' : 'TẮT'}
                        </button>
                    </div>
                </div>

                <!-- Scenario Pills -->
                <div class="flex flex-wrap gap-1.5">${scBtns}</div>

                <!-- Active scenario summary + Mitigation command -->
                <div class="text-xs rounded-xl bg-slate-900/75 border border-slate-800 px-3 py-2 flex flex-col gap-1">
                    <div class="text-slate-200">${esc(sc.desc)}</div>
                    ${state.mitigated ? `<div class="font-mono text-[11px] text-emerald-300">🛡️ Rule đang chạy: <code>${esc(sc.mitigationCmd)}</code></div>` : ''}
                </div>

                <!-- Interactive Topology + Live Server Gauges -->
                <div class="grid grid-cols-1 xl:grid-cols-[1fr_220px] gap-3 items-stretch">
                    <div class="rounded-xl bg-[#090f1d] border border-slate-800 p-2 flex flex-col justify-center">
                        ${renderTopologySvg(state.scenario, state.tap, state.running, state.mitigated)}
                        <div class="flex items-center justify-between px-2 pt-1 text-[11px] text-slate-400 border-t border-slate-800/80">
                            <span>Đầu dò đang bắt tại: <b class="text-cyan-300 font-mono">${esc(TAPS[state.tap].label)}</b></span>
                            <span class="font-mono">${state.running ? '● LIVE CAPTURE' : '○ PAUSED'}</span>
                        </div>
                    </div>
                    <div class="rounded-xl bg-slate-900/75 border border-slate-800 p-3 flex flex-col justify-between gap-2">
                        <div class="text-[11px] font-mono uppercase text-slate-400 font-bold">Telemetry · Victim Server</div>
                        ${gauge('CPU Load', m.cpu, '%', m.cpu, m.cpu > 70)}
                        ${gauge('Bandwidth', m.bw, ' Mbps', (m.bw / 1000) * 100, m.bw > 500)}
                        ${gauge('SYN_RECV Queue', m.syn, '', (m.syn / 4096) * 100, m.syn > 500)}
                        ${gauge('Packets / sec', m.pps.toLocaleString(), ' pps', (m.pps / 55000) * 100, m.pps > 10000)}
                    </div>
                </div>

                <!-- View Switcher: Wireshark GUI vs tshark CLI vs Linux System & IDS Logs -->
                <div class="flex flex-wrap items-center justify-between gap-2 pt-1">
                    <div class="flex flex-wrap items-center gap-1.5">
                        <button type="button" class="text-xs px-3 py-1.5 rounded-lg font-bold border ${state.tab === 'pcap' ? 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'}" data-sim-tab="pcap">🦈 Wireshark GUI (${filtered.length}/${state.packets.length})</button>
                        <button type="button" class="text-xs px-3 py-1.5 rounded-lg font-bold border ${state.tab === 'tshark' ? 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'}" data-sim-tab="tshark">⌨️ tshark CLI</button>
                        <button type="button" class="text-xs px-3 py-1.5 rounded-lg font-bold border ${state.tab === 'logs' ? 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'}" data-sim-tab="logs">💻 Linux &amp; Suricata Logs</button>
                    </div>
                    ${state.tab === 'pcap' || state.tab === 'tshark' ? `
                    <div class="flex items-center gap-1.5 flex-1 max-w-md">
                        <input id="ddos-filter-in" type="text" value="${esc(state.filter)}" placeholder="${state.tab === 'tshark' ? 'tshark -Y filter' : 'Wireshark Display Filter'}, vd: ${esc(sc.quickFilter)}" class="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1 text-xs font-mono text-cyan-200 focus:outline-none focus:border-cyan-400" />
                        <button type="button" class="btn-secondary text-[11px] py-1 px-2 whitespace-nowrap" data-sim-filter="${esc(sc.quickFilter)}" title="Áp dụng bộ lọc gợi ý cho dạng tấn công này">⚡ Lọc chuẩn</button>
                        ${state.filter ? `<button type="button" class="btn-secondary text-[11px] py-1 px-2" data-sim-filter="">✕</button>` : ''}
                    </div>` : ''}
                </div>

                ${state.tab === 'pcap' ? `
                <!-- Wireshark Packet List -->
                <div class="rounded-xl border border-slate-800 overflow-hidden bg-[#070d19]">
                    <div class="overflow-x-auto max-h-[250px] overflow-y-auto">
                        <table class="w-full text-[11.5px] border-collapse ddos-pkt-tbl">
                            <thead class="sticky top-0 bg-slate-900 text-slate-400 text-left">
                                <tr><th>No.</th><th>Time</th><th>Source</th><th>Destination</th><th>Proto</th><th class="text-right">Len</th><th>Info</th></tr>
                            </thead>
                            <tbody>${rows || `<tr><td colspan="7" class="text-center py-5 text-slate-500">Không có gói tin khớp bộ lọc <code>${esc(state.filter)}</code>.</td></tr>`}</tbody>
                        </table>
                    </div>
                </div>

                <!-- Packet Inspector (Click any row) -->
                ${sel ? `
                <div class="rounded-xl border border-slate-800 bg-slate-900/70 p-3 text-[11.5px] font-mono space-y-1">
                    <div class="text-cyan-300 font-bold">📦 Frame #${sel.no} — ${sel.len} bytes on wire (${esc(TAPS[state.tap].short)})</div>
                    <div class="text-slate-300">▸ <b>L2:</b> ${esc(sel.layers.l2)}</div>
                    <div class="text-slate-300">▸ <b>L3:</b> ${esc(sel.layers.l3)}</div>
                    <div class="text-amber-300">▸ <b>L4:</b> ${esc(sel.layers.l4)}</div>
                </div>` : ''}
                ` : state.tab === 'tshark' ? `
                <!-- tshark CLI Live Stream -->
                <div class="rounded-xl border border-slate-800 bg-[#060b14] overflow-hidden">
                    <div class="flex items-center justify-between px-3 py-1.5 bg-slate-900/90 border-b border-slate-800 text-[11px] font-mono">
                        <span class="text-cyan-300 truncate">$ ${esc(tsharkOut.cmd)}</span>
                        <button type="button" class="btn-secondary text-[10.5px] py-0.5 px-2 ml-2 shrink-0" data-sim-copy="${esc(tsharkOut.cmd)}">📋 Copy lệnh</button>
                    </div>
                    <pre class="p-3 text-[11.5px] font-mono text-sky-200 overflow-x-auto max-h-[270px] overflow-y-auto leading-relaxed">${esc(tsharkOut.text)}</pre>
                </div>
                ` : `
                <!-- System & Suricata Logs -->
                <pre class="rounded-xl border border-slate-800 bg-[#060b14] p-3.5 text-[11.5px] font-mono text-emerald-300 overflow-x-auto leading-relaxed">${esc(buildSystemLogs(state.scenario, state.mitigated))}</pre>
                `}
            </div>`;
        }

        function tick() {
            if (!document.body.contains(container)) { stop(); return; }
            if (!state.running) return;
            state.seq++;
            const tSec = (Date.now() - state.t0) / 1000;
            state.packets.push(makePacket(state.seq, tSec, state.scenario, state.tap, state.mitigated));
            if (state.packets.length > 60) state.packets.shift();
            // Do not wipe input focus while typing filter
            if (document.activeElement && document.activeElement.id === 'ddos-filter-in') return;
            renderAll();
        }

        if (!container.dataset.ddosBound) {
            container.dataset.ddosBound = '1';
            container.addEventListener('click', (e) => {
                const scEl = e.target.closest('[data-sim-sc]');
                if (scEl) {
                    state.scenario = scEl.dataset.simSc;
                    state.filter = '';
                    state.packets = [];
                    state.seq = 0;
                    state.t0 = Date.now();
                    for (let i = 0; i < 6; i++) {
                        state.seq++;
                        state.packets.push(makePacket(state.seq, i * 0.0011, state.scenario, state.tap, state.mitigated));
                    }
                    state.selectedNo = state.packets[state.packets.length - 1].no;
                    renderAll();
                    return;
                }
                const tapEl = e.target.closest('[data-sim-tap]');
                if (tapEl) {
                    state.tap = tapEl.dataset.simTap;
                    state.seq++;
                    state.packets.push(makePacket(state.seq, (Date.now() - state.t0) / 1000, state.scenario, state.tap, state.mitigated));
                    renderAll();
                    return;
                }
                const actEl = e.target.closest('[data-sim-act]');
                if (actEl) {
                    const a = actEl.dataset.simAct;
                    if (a === 'toggle-run') state.running = !state.running;
                    if (a === 'clear') { state.packets = []; state.selectedNo = null; }
                    if (a === 'toggle-mit') state.mitigated = !state.mitigated;
                    renderAll();
                    return;
                }
                const tabEl = e.target.closest('[data-sim-tab]');
                if (tabEl) {
                    state.tab = tabEl.dataset.simTab;
                    renderAll();
                    return;
                }
                const fltEl = e.target.closest('[data-sim-filter]');
                if (fltEl) {
                    state.filter = fltEl.dataset.simFilter;
                    renderAll();
                    return;
                }
                const cpEl = e.target.closest('[data-sim-copy]');
                if (cpEl) {
                    const txt = cpEl.dataset.simCopy || '';
                    if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
                    cpEl.textContent = '✅ Đã copy';
                    setTimeout(() => { cpEl.textContent = '📋 Copy lệnh'; }, 1200);
                    return;
                }
                const pktEl = e.target.closest('[data-sim-pkt]');
                if (pktEl) {
                    state.selectedNo = Number(pktEl.dataset.simPkt);
                    renderAll();
                }
            });

            container.addEventListener('input', (e) => {
                if (e.target && e.target.id === 'ddos-filter-in') {
                    state.filter = e.target.value;
                    renderAll();
                    const inp = document.getElementById('ddos-filter-in');
                    if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); }
                }
            });
        }

        renderAll();
        timer = setInterval(tick, 950);
    }

    window.DdosSimulator = { mount, stop };
})();
