import requests


def parse_cookie_string(cookie_string: str) -> dict[str, str]:
    cookies: dict[str, str] = {}
    for part in cookie_string.split(";"):
        item = part.strip()
        if not item or "=" not in item:
            continue
        key, value = item.split("=", 1)
        cookies[key.strip()] = value.strip()
    return cookies


def test_pachong() -> None:
    url = "https://www.bilibili.com/match/game?gid=48&sid=731"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    cookie_string = "enable_web_push=DISABLE; enable_feed_channel=ENABLE; DedeUserID=1555002514; DedeUserID__ckMd5=f2bfe36ed47737e4; header_theme_version=OPEN; rpdid=0zbfvUqviE|cOPymjyl|2b8|3w1Udg28; theme-tip-show=SHOWED; theme-avatar-tip-show=SHOWED; CURRENT_BLACKGAP=0; theme-switch-show=SHOWED; theme_style=dark; LIVE_BUVID=AUTO5417551455403281; hit-dyn-v2=1; buvid3=542F5A3D-1491-B5A1-37B8-D5CB969A114666802infoc; b_nut=1766640966; _uuid=3DAFF1B8-833B-28710-E1038-188F210103898746936infoc; buvid_fp=7a7d954b7fc62c9c326114bbf8ac5b20; PVID=1; home_feed_column=5; buvid4=127FC508-9A38-35C6-D251-F606554BC3C944894-026032717-O6Nz723dP8ERiMB7ED75/g%3D%3D; CURRENT_QUALITY=80; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NzU4MDg2MTEsImlhdCI6MTc3NTU0OTM1MSwicGx0IjotMX0.0WKUwP01ZGVRKddT5tNQ0sHRHxY3H_5Qxxf7Tty4Ci4; bili_ticket_expires=1775808551; SESSDATA=552c92e7%2C1791101412%2C10c13%2A41CjCRxuYfLbiDcUPl6kdEUJfXVxd7_bF4hQWZJ-krqCbIKI-wEPvTamNGVKFjYpAw3x8SVlktZzE0X3ppOG9kN0hrMjVITVZsdzVVQTFCWWwwY3VSTmxpTTBiSzNKWmNFOXlsNi0tSEJKTjF1M29Fb2F4NG9oVW1jajhFRldxN3ZyczBqV0VaUGF3IIEC; bili_jct=ee60c61e852318af4f24bafd2dd34755; browser_resolution=1897-1088; bp_t_offset_1555002514=1188549868939902976; CURRENT_FNVAL=2000; bmg_af_switch=1; bmg_src_def_domain=i0.hdslb.com; sid=q4jiv6ck; b_lsid=F6340F01_19D6C192730"
    if not cookie_string:
        raise RuntimeError("未检测到环境变量 BILI_COOKIE，请先设置后再运行。")

    cookies = parse_cookie_string(cookie_string)
    response = requests.get(url, headers=headers, cookies=cookies, timeout=20)

    assert response.status_code == 200, (
        f"请求失败，status_code={response.status_code}"
    )

    output_path = "pachong_result.html"
    with open(output_path, "wb") as f:
        f.write(response.content)


if __name__ == "__main__":
    test_pachong()
