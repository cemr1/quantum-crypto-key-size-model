import dpkt, struct, socket, collections, sys
GROUPS = {0x11ec:"X25519MLKEM768", 0x6399:"X25519Kyber768Draft00", 0x001d:"x25519", 0x0017:"secp256r1", 0x0018:"secp384r1", 0x0019:"secp521r1", 0x0100:"ffdhe2048", 0x11eb:"SecP256r1MLKEM768", 0x11ed:"SecP384r1MLKEM1024", 0x0200:"MLKEM512?"}
def g(x): return GROUPS.get(x, hex(x))
def parse_ext(b):
    out = {}; i = 0
    while i + 4 <= len(b):
        t, l = struct.unpack("!HH", b[i:i+4]); out[t] = b[i+4:i+4+l]; i += 4 + l
    return out
def parse_hello(hs, kind):
    # hs = handshake body (after 4-byte header)
    i = 2 + 32; sl = hs[i]; i += 1 + sl
    if kind == 1:
        cl = struct.unpack("!H", hs[i:i+2])[0]; i += 2 + cl
        cm = hs[i]; i += 1 + cm
    else:
        i += 2 + 1  # cipher suite, compression
    el = struct.unpack("!H", hs[i:i+2])[0]; i += 2
    return parse_ext(hs[i:i+el])
res = []
flows = collections.defaultdict(bytes)
f = open(sys.argv[1], "rb")
try: rd = dpkt.pcapng.Reader(f)
except Exception: f.seek(0); rd = dpkt.pcap.Reader(f)
pend = {}
def handle(ht, body, sport, dport, ts):
    ext = parse_hello(body, ht)
    if ht == 1:
        sni = ""
        if 0 in ext and len(ext[0]) > 5: sni = ext[0][5:].decode(errors="ignore")
        sg = [g(x) for x in struct.unpack(f"!{(len(ext[10])-2)//2}H", ext[10][2:])] if 10 in ext else []
        ks = []
        if 51 in ext:
            j = 2
            while j < len(ext[51]): grp, kl = struct.unpack("!HH", ext[51][j:j+4]); ks.append(g(grp)); j += 4 + kl
        res.append(("CH", ts, sport, dport, sni, sg, ks))
    else:
        grp = g(struct.unpack("!H", ext[51][:2])[0]) if 51 in ext and len(ext[51]) >= 2 else "-"
        res.append(("SH", ts, sport, dport, "", [], [grp]))
for ts, buf in rd:
    try:
        eth = dpkt.ethernet.Ethernet(buf); ip = eth.data
        if not isinstance(ip, (dpkt.ip.IP, dpkt.ip6.IP6)): continue
        tcp = ip.data
        if not isinstance(tcp, dpkt.tcp.TCP) or not tcp.data: continue
        key = (tcp.sport, tcp.dport, bytes(ip.src) if hasattr(ip,'src') else b'')
        d = tcp.data
        if key in pend:
            buf2, need, ht = pend[key]; buf2 += d
            if len(buf2) >= need:
                del pend[key]; handle(ht, buf2[:need], tcp.sport, tcp.dport, ts)
            else: pend[key] = (buf2, need, ht)
            continue
        if len(d) < 6 or d[0] != 0x16 or d[1] != 3: continue
        rec_len = struct.unpack("!H", d[3:5])[0]; hs = d[5:]
        if len(hs) < 4 or hs[0] not in (1, 2): continue
        ht = hs[0]; bl = int.from_bytes(hs[1:4], "big"); body = hs[4:]
        if len(body) >= bl: handle(ht, body[:bl], tcp.sport, tcp.dport, ts)
        else: pend[key] = (body, bl, ht)
    except Exception as e:
        continue
ch = [r for r in res if r[0]=="CH"]; sh = [r for r in res if r[0]=="SH"]
print("ClientHello:", len(ch), " ServerHello:", len(sh))
# pair by ports (client sport == SH dport)
bysp = {}
for r in sh: bysp.setdefault(r[3], []).append(r)
rows = collections.Counter()
for r in ch:
    s = bysp.get(r[2], [])
    sel = s[0][6][0] if s else "(no ServerHello seen)"
    offer = "hybrid in supported_groups" if any("MLKEM" in x or "Kyber" in x for x in r[5]) else "no hybrid offered"
    rows[(r[4] or "(no SNI)", offer, sel)] += 1
for (sni, offer, sel), n in sorted(rows.items(), key=lambda x: -x[1])[:40]:
    print(f"{n:>3}  {sni:<40} {offer:<28} selected: {sel}")
print("\nFirst ClientHello supported_groups:", ch[0][5] if ch else None, "key_share:", ch[0][6] if ch else None)
