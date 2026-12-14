"""把中文提问里的术语映射成英文命令词"""
TERM_MAP = {
    "生成树": ["spanning-tree", "stp"],
    "链路聚合": ["eth-trunk", "channel-group", "link-aggregation"],
    "端口安全": ["port-security", "max-mac-count"],
    "端口镜像": ["monitor session", "mirroring-group", "port-mirroring"],
    "访问控制": ["acl", "access-list"],
    "地址转换": ["nat", "ip nat"],
    "静态路由": ["ip route", "ip route-static"],
    "虚拟路由冗余": ["vrrp"],
    "认证": ["authentication", "dot1x"],
}

ACTION = {
    "查看": ["show", "display"],
    "配置": ["configure"],
    "允许": ["allowed", "allow-pass", "permit"],
    "拒绝": ["deny"],
}


def expand(query: str) -> str:
    extra = []
    for zh, ens in TERM_MAP.items():
        if zh in query:
            extra += ens
    for zh, ens in ACTION.items():
        if zh in query:
            extra += ens
    if not extra:
        return query
    return query + " " + " ".join(dict.fromkeys(extra))
