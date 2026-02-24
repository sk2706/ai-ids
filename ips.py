def block_ip(ip, blocked_list):
    if ip not in blocked_list:
        blocked_list.append(ip)
    return blocked_list