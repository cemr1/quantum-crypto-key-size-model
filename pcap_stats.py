import dpkt, collections, sys
f = open(sys.argv[1], "rb"); rd = dpkt.pcapng.Reader(f)
print("linktype", rd.datalink())
c = collections.Counter(); ports = collections.Counter(); n = 0
for ts, buf in rd:
    n += 1
    try:
        eth = dpkt.ethernet.Ethernet(buf); ip = eth.data
        if isinstance(ip, (dpkt.ip.IP, dpkt.ip6.IP6)):
            p = ip.data
            if isinstance(p, dpkt.tcp.TCP):
                c["tcp"] += 1
                if 443 in (p.sport, p.dport): c["tcp443"] += 1; 
                if p.data and p.data[:1] == b"\x16": c["tcp_tls_handshake_record_start"] += 1
            elif isinstance(p, dpkt.udp.UDP):
                c["udp"] += 1
                if 443 in (p.sport, p.dport): c["udp443(QUIC?)"] += 1
            else: c["other_ip"] += 1
        else: c[type(ip).__name__] += 1
    except Exception: c["err"] += 1
print(n, dict(c))
